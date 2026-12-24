
class ToolRegistry:

    def __init__(self):
        self.tools = {}

    def register(self, name, func, description, parameters):
        """
        注册一个工具
        """

        if name in self.tools:
            raise ValueError(f"Tool already exists: {name}")

        self.tools[name] = {
            "name": name,
            "function": func,
            "description": description,
            "parameters": parameters
        }

    def get(self, name):
        """
        根据名称获取工具
        """

        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")

        return self.tools[name]

    def list_tools(self):
        """
        获取全部工具
        """

        return list(self.tools.values())

    def get_schemas(self):
        """
        获取可以发送给 LLM 的工具描述
        """

        schemas = []

        for tool in self.tools.values():

            schemas.append({
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool["description"],
                    "parameters": tool["parameters"]
                }
            })

        return schemas
