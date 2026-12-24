
from runtime.event_bus import EventBus
from runtime.listeners import (
    console_logger,
    tool_monitor,
    agent_monitor
)

# 创建事件总线
event_bus = EventBus()

# 注册监听器
event_bus.subscribe("*", console_logger)
event_bus.subscribe("tool_end", tool_monitor)
event_bus.subscribe("agent_end", agent_monitor)

# 发布事件
event_bus.publish("agent_start", {
    "task": "计算12乘以30"
})

event_bus.publish("tool_start", {
    "name": "multiply"
})

event_bus.publish("tool_end", {
    "name": "multiply",
    "result": 360
})

event_bus.publish("agent_end", {
    "status": "finished"
})
