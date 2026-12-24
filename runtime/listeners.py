
def console_logger(event):
    print(
        f"[EVENT] {event['type']} | "
        f"{event['data']}"
    )


def tool_monitor(event):
    if event["type"] == "tool_end":
        print(
            "[MONITOR] Tool execution completed:",
            event["data"]["name"]
        )


def agent_monitor(event):
    if event["type"] == "agent_end":
        print(
            "[MONITOR] Agent task finished"
        )
