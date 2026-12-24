
import json

from tools.registry import ToolRegistry
from tools.executor import ToolExecutor
from tools.math_tools import get_math_tools

import llm_client


# =====================================
# 1. 真实 LLM：调用模型 API 并转换为 Agent 期望的格式
# =====================================

def call_llm(messages, tools=None):

    response = llm_client.generate(messages, tools=tools)

    tool_calls = []
    content_parts = []

    for item in response.output:
        item_type = getattr(item, "type", None)

        if item_type == "function_call":
            arguments = item.arguments
            tool_calls.append({
                "id": item.call_id,
                "name": item.name,
                "arguments": (
                    json.loads(arguments) if isinstance(arguments, str) and arguments
                    else (arguments or {})
                )
            })

        elif item_type == "message":
            for part in item.content:
                if getattr(part, "type", None) == "output_text":
                    content_parts.append(part.text)

    return {
        "tool_calls": tool_calls,
        "content": "".join(content_parts) if content_parts else None
    }


# =====================================
# 2. Agent State
# =====================================

class AgentState:

    def __init__(self):
        self.messages = []
        self.status = "idle"
        self.iteration = 0
        self.error = None
        self.current_task = None


# =====================================
# 3. Agent Runtime
# =====================================

class Agent:

    def __init__(self, llm, executor,event_bus, max_iterations=10):

        self.llm = llm
        self.executor = executor
        self.event_bus = event_bus
        self.max_iterations = max_iterations
        self.state = AgentState()

    def run(self, user_input):

        state = self.state

        state.status = "running"
        self.event_bus.publish("agent_start", {
            "task":user_input}
        )
        state.iteration = 0
        state.error = None
        state.current_task = user_input

        state.messages.append({
            "role": "user",
            "content": user_input
        })

        try:

            while state.iteration < self.max_iterations:

                state.iteration += 1

                print(f"\n[Iteration {state.iteration}]")

                # 1. 请求模型
                self.event_bus.publish("llm_start",{
                        "iteration": state.iteration
                        })
                response = self.llm(state.messages)
                self.event_bus.publish("llm_end",{
                        "iteration": state.iteration
                        })

                tool_calls = response["tool_calls"]

                # 2. 没有工具调用，结束任务
                if not tool_calls:

                    answer = response["content"]

                    state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    state.status = "finished"
                    self.event_bus.publish("agent_end", {
                        "status": state.status,
                        "answer": answer
                    })

                    print("[Final Answer]", answer)

                    return answer

                # 3. 保存模型生成的工具调用
                state.messages.append({
                    "role": "assistant",
                    "tool_calls": tool_calls
                })

                # 4. 通过 Executor 执行工具
                for call in tool_calls:

                    name = call["name"]
                    arguments = call["arguments"]

                    print(f"[Tool Call] {name}({arguments})")
                    self.event_bus.publish("tool_start",{
                        "name":name,
                        "arguments": arguments
                    })
                    result = self.executor.execute(
                        name,
                        arguments
                    )
                    self.event_bus.publish("tool_end",{
                        "name":name,
                        "result": result
                    })

                    print("[Tool Result]", result)

                    # 5. 将结果反馈给模型
                    state.messages.append({
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": json.dumps(
                            result,
                            ensure_ascii=False
                        )
                    })

            raise RuntimeError(
                "Maximum iterations exceeded"
            )

        except Exception as e:

            state.error = str(e)
            state.status = "failed"

            raise


# =====================================
# 4. 初始化工具系统
# =====================================

registry = ToolRegistry()

get_math_tools(registry)

executor = ToolExecutor(registry)


# =====================================
# 5. 启动 Agent
# =====================================

if __name__ == "__main__":
    from runtime.event_bus import EventBus
    from runtime.listeners import (
        console_logger,
        tool_monitor,
        agent_monitor
    )

    event_bus = EventBus()

    event_bus.subscribe("*", console_logger)
    event_bus.subscribe("tool_end", tool_monitor)
    event_bus.subscribe("agent_end", agent_monitor)

    tool_schemas = registry.get_schemas()

    agent = Agent(
        llm=lambda messages: call_llm(messages, tools=tool_schemas),
        executor=executor,
        event_bus=event_bus,
        max_iterations=10
    )



    try:

        result = agent.run(
            "先计算12乘以30，然后将结果加上40"
        )

    except Exception as e:

        print("[Agent Error]", e)

    print("\n========== Agent State ==========")

    print("Status:", agent.state.status)
    print("Iteration:", agent.state.iteration)
    print("Error:", agent.state.error)

    print("\n========== Messages ==========")

    for message in agent.state.messages:
        print(message)
