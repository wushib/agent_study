
import json
import os
from dotenv import load_dotenv
from openai import OpenAI

# 加载环境变量
load_dotenv(override=True)

# 模型配置
MODEL = os.environ["MODEL_NAME"]

# 初始化客户端
client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ["OPENAI_BASE_URL"]
)


def _convert_tools(tools):
    """把 Chat Completions 格式的工具 Schema 转换为 Responses API 格式"""
    converted = []
    for tool in tools:
        fn = tool.get("function", tool)
        converted.append({
            "type": "function",
            "name": fn["name"],
            "description": fn.get("description", ""),
            "parameters": fn.get("parameters", {"type": "object", "properties": {}}),
        })
    return converted


def _convert_messages(messages):
    """把 Chat Completions 格式的消息转换为 Responses API 的 input"""
    items = []
    for msg in messages:
        role = msg["role"]

        if role == "tool":
            items.append({
                "type": "function_call_output",
                "call_id": msg["tool_call_id"],
                "output": msg["content"],
            })
            continue

        if role == "assistant" and msg.get("tool_calls"):
            if msg.get("content"):
                items.append({"role": "assistant", "content": msg["content"]})
            for call in msg["tool_calls"]:
                fn = call.get("function", call)
                arguments = fn.get("arguments", "{}")
                if not isinstance(arguments, str):
                    arguments = json.dumps(arguments, ensure_ascii=False)
                items.append({
                    "type": "function_call",
                    "call_id": call["id"],
                    "name": fn["name"],
                    "arguments": arguments,
                })
            continue

        items.append({"role": role, "content": msg["content"]})

    return items


def generate(messages, tools=None):
    """
    调用真实 LLM API

    messages: 对话历史
    tools: 工具 Schema
    """

    request_params = {
        "model": MODEL,
        "input": _convert_messages(messages),
    }

    # 只有传入工具时才启用 Function Calling
    if tools:
        request_params["tools"] = _convert_tools(tools)
        request_params["tool_choice"] = "auto"

    # 可选：通过环境变量 REASONING_EFFORT 控制推理强度
    # 当前模型支持 low / medium / high / xhigh，不支持 none
    reasoning_effort = os.getenv("REASONING_EFFORT")
    if reasoning_effort:
        request_params["reasoning_effort"] = reasoning_effort

    # gpt-6.2-sol 在 /v1/chat/completions 上无法同时使用 function tools 和推理，
    # 因此统一走 /v1/responses
    response = client.responses.create(
        **request_params
    )
    return response
