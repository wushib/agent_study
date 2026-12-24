from llm_client import generate

from tools.registry import ToolRegistry
from tools.math_tools import get_math_tools


# 1. 初始化工具注册中心
registry = ToolRegistry()

# 2. 注册数学工具
get_math_tools(registry)

# 3. 获取工具 Schema
tool_schemas = registry.get_schemas()

print("========== Available Tools ==========")

for tool in tool_schemas:
    print(tool["function"]["name"])


# 4. 向真实模型发送工具描述
messages = [
    {
        "role": "user",
        "content": "请使用乘法工具计算12乘以30。"
    }
]

response = generate(
    messages=messages,
    tools=tool_schemas
)


# 5. 查看模型返回结果
print("\n========== LLM Response ==========")

print(response.model_dump_json(indent=2))