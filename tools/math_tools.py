
def multiply(a: float, b: float) -> float:
    return a * b


def add(a: float, b: float) -> float:
    return a + b


def get_math_tools(registry):

    registry.register(
        name="multiply",
        func=multiply,
        description="计算两个数字的乘积",
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"],
            "additionalProperties": False
        }
    )

    registry.register(
        name="add",
        func=add,
        description="计算两个数字的和",
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"],
            "additionalProperties": False
        }
    )
