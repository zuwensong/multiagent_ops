# agents/executor.py
import time
import random
import queue
from agents.base import BaseAgent
from messages import MsgType


class ExecutorAgent(BaseAgent):
    def __init__(self, name: str, inbound: queue.Queue, outbound: queue.Queue):
        super().__init__(name, inbound, outbound)

    def _execute_action(self, action: str, context: dict) -> dict:
        self.logger.info(f"执行操作: {action}, 上下文: {context}")
        time.sleep(random.uniform(1.0, 2.5))
        success = random.random() > 0.1
        return {
            "action": action,
            "success": success,
            "message": f"动作 {action} 执行{'成功' if success else '失败'}",
            "details": f"已在 {context.get('host', 'unknown')} 上完成 {action}"
        }

    def run(self):
        self.logger.info("执行Agent启动，等待执行指令...")
        while not self._stop_event.is_set():
            try:
                msg = self.inbound.get(timeout=1)
                if msg.msg_type == MsgType.EXEC_CMD and msg.receiver == self.name:
                    payload = msg.payload
                    actions = payload.get("actions", [])
                    context = payload.get("context", {})
                    results = []
                    for action in actions:
                        res = self._execute_action(action, context)
                        if not res["success"]:
                            self.logger.warning(f"动作 {action} 失败，重试一次")
                            time.sleep(1)
                            res = self._execute_action(action, context)
                        results.append(res)
                    self.send_message(MsgType.EXEC_RESULT, "Coordinator",
                                      {"task_id": payload.get("task_id"),
                                       "results": results,
                                       "original_alert": payload.get("alert")})
                    self.logger.info(f"执行完成: {[r['message'] for r in results]}")
            except queue.Empty:
                continue