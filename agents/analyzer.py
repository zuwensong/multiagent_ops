# agents/analyzer.py
import time
import random
import queue
from agents.base import BaseAgent
from messages import MsgType


class AnalyzerAgent(BaseAgent):
    def __init__(self, name: str, inbound: queue.Queue, outbound: queue.Queue):
        super().__init__(name, inbound, outbound)
        self.fix_knowledge = {
            "cpu": {"root_cause": "CPU负载过高，可能存在进程死循环或流量突增",
                    "fix_actions": ["scale_out", "restart_service", "throttle_traffic"]},
            "memory": {"root_cause": "内存使用率过高，可能存在内存泄漏或缓存堆积",
                       "fix_actions": ["clear_cache", "increase_memory", "restart_service"]},
            "disk": {"root_cause": "磁盘空间不足，日志或临时文件过多",
                     "fix_actions": ["cleanup_logs", "expand_volume", "archive_data"]}
        }

    def _analyze(self, alert: dict) -> dict:
        metric = alert.get("metric", "")
        value = alert.get("value", 0)
        kb = self.fix_knowledge.get(metric, {})
        if not kb:
            return {"root_cause": "未知指标异常", "suggested_actions": ["notify_admin"], "confidence": 0.5}
        threshold = alert.get("threshold", 80)
        confidence = min(0.95, 0.6 + (value - threshold) / 50)
        return {
            "metric": metric, "value": value,
            "root_cause": kb["root_cause"],
            "suggested_actions": kb["fix_actions"],
            "confidence": round(confidence, 2)
        }

    def run(self):
        self.logger.info("分析Agent启动，等待分析请求...")
        while not self._stop_event.is_set():
            try:
                msg = self.inbound.get(timeout=1)
                if msg.msg_type == MsgType.ANALYSIS_REQUEST and msg.receiver == self.name:
                    self.logger.info(f"收到分析请求: {msg.payload}")
                    result = self._analyze(msg.payload)
                    time.sleep(random.uniform(0.5, 1.5))
                    self.send_message(MsgType.ANALYSIS_RESULT, "Coordinator",
                                      {"analysis": result, "original_alert": msg.payload})
                    self.logger.info(f"分析完成: {result['root_cause']} -> {result['suggested_actions']}")
            except queue.Empty:
                continue