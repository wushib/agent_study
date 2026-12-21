# def run_agent(task):
#     messages = [
#         {"role":"user","content":"task"}
#     ]
#     for step in range(10):
#         response = model.generate(messages)
#         messages.append(response)
#         if not response.tool_calls:
#             return response.content
#         for call in response.tool_calls:
#             result = execute_tool(call)
#             messages.append(result)

import json


# 1. Tool
def mulity(a, b):
    return a * b


# 2. Mock LLM
def mock_llm(messages):
    last_message = messages[-1]

    if last_message["role"] == "user":
        return {
            "role": "assistant",
            "tool_call": {
                "name": "mulity",
                "arguments": {
                    "a": 12,
                    "b": 30
                }
            }
        }

    if last_message["role"] == "tool":
        return {
            "role": "assistant",
            "content": f"计算结果为：{last_message['content']}"
        }

    raise ValueError("Unknown message type")


# 3. Tool Registry
TOOLS = {
    "mulity": mulity
}


# 4. Tool Executor
def execute_tool(call):
    name = call["name"]
    arguments = call["arguments"]

    return TOOLS[name](**arguments)


# 5. Agent Runtime
def run_agent(task):
    messages = [
        {"role": "user", "content": task}
    ]

    for step in range(10):

        response = mock_llm(messages)
        messages.append(response)

        print(f"\n[Step {step + 1}] LLM:")
        print(json.dumps(
            response,
            ensure_ascii=False,
            indent=2
        ))

        if "tool_call" not in response:
            return response["content"]

        result = execute_tool(response["tool_call"])

        messages.append({
            "role": "tool",
            "content": str(result)
        })

        print(f"[Tool Result] {result}")

    raise RuntimeError("Step budget exhausted")


if __name__ == "__main__":
    result = run_agent("计算12加30")

    print("\n[Final Answer]")
    print(result)
