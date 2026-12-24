
from tools.registry import ToolRegistry
from tools.executor import ToolExecutor
from tools.math_tools import get_math_tools

# 1. 创建 Registry
registry = ToolRegistry()

# 2. 注册工具
get_math_tools(registry)

# 3. 创建 Executor
executor = ToolExecutor(registry)

# 4. 查看所有工具
print("========== Registered Tools ==========")

for tool in registry.list_tools():
    print(tool["name"], "-", tool["description"])

# 5. 查看 LLM 所需的工具 Schema
print("\n========== Tool Schemas ==========")

print(registry.get_schemas())

# 6. 执行工具
print("\n========== Tool Execution ==========")

result1 = executor.execute(
    "multiply",
    {"a": 12, "b": 30}
)

print(result1)

result2 = executor.execute(
    "add",
    {"a": 360, "b": 40}
)

print(result2)

# 7. 测试未知工具
print("\n========== Error Test ==========")

result3 = executor.execute(
    "unknown_tool",
    {"a": 1}
)

print(result3)
