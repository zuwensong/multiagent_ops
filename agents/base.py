# agents/base.py
import queue
import threading
import logging
from messages import Message, MsgType


class BaseAgent(threading.Thread):
    def __init__(self, name: str, inbound: queue.Queue, outbound: queue.Queue):
        super().__init__(name=name, daemon=True)
        self.name = name
        self.inbound = inbound
        self.outbound = outbound
        self._stop_event = threading.Event()
        self.logger = logging.getLogger(f'Agent.{name}')

    def send_message(self, msg_type: MsgType, receiver: str, payload: dict):
        msg = Message(msg_type=msg_type, sender=self.name, receiver=receiver, payload=payload)
        self.outbound.put(msg)

    def stop(self):
        self._stop_event.set()

    def run(self):
        raise NotImplementedError