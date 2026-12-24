
import json
from jsonschema import validate, ValidationError


class ToolExecutor:

    def __init__(self, registry):
        self.registry = registry

    def execute(self, name, arguments):

        try:
            # 1. 查找工具
            tool = self.registry.get(name)

        except ValueError as e:
            return self._error(
                name,
                "tool_not_found",
                str(e)
            )

        try:
            # 2. 解析 JSON
            if isinstance(arguments, str):
                arguments = json.loads(arguments)

        except json.JSONDecodeError as e:
            return self._error(
                name,
                "invalid_json",
                str(e)
            )

        try:
            # 3. Schema 校验
            validate(
                instance=arguments,
                schema=tool["parameters"]
            )

        except ValidationError as e:
            return self._error(
                name,
                "validation_error",
                e.message
            )

        try:
            # 4. 执行工具
            result = tool["function"](**arguments)

            return {
                "success": True,
                "tool_name": name,
                "error_type": None,
                "error": None,
                "result": result
            }

        except Exception as e:
            return self._error(
                name,
                "execution_error",
                str(e)
            )

    @staticmethod
    def _error(name, error_type, message):

        return {
            "success": False,
            "tool_name": name,
            "error_type": error_type,
            "error": message,
            "result": None
        }
