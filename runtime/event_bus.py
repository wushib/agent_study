
from collections import defaultdict
from datetime import datetime


class EventBus:

    def __init__(self):
        self.listeners = defaultdict(list)

    # 注册监听器
    def subscribe(self, event_type, callback):
        self.listeners[event_type].append(callback)

    # 发布事件
    def publish(self, event_type, data=None):

        event = {
            "type": event_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }

        # 调用对应的监听器
        for callback in self.listeners[event_type]:
            callback(event)

        return event
