# agents/monitor.py
import time
import random
import queue
from agents.base import BaseAgent
from messages import MsgType


class MonitorAgent(BaseAgent):
    def __init__(self, name: str, inbound: queue.Queue, outbound: queue.Queue, check_interval=3.0):
        super().__init__(name, inbound, outbound)
        self.check_interval = check_interval
        self.thresholds = {"cpu": 80.0, "memory": 85.0, "disk": 90.0}

    def _collect_metrics(self):
        return {
            "cpu": random.uniform(10, 95),
            "memory": random.uniform(20, 95),
            "disk": random.uniform(30, 95)
        }

    def run(self):
        self.logger.info(f"监控Agent启动，检查间隔 {self.check_interval} 秒")
        while not self._stop_event.is_set():
            metrics = self._collect_metrics()
            for metric, value in metrics.items():
                if value > self.thresholds[metric]:
                    self.logger.warning(f"检测到异常: {metric} {value:.1f}%")
                    self.send_message(MsgType.ALERT, "Coordinator", {
                        "metric": metric, "value": round(value, 1),
                        "threshold": self.thresholds[metric],
                        "host": "server-01", "timestamp": time.time()
                    })
            time.sleep(self.check_interval)