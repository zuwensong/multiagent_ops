# agents/coordinator.py
import queue
from agents.base import BaseAgent
from messages import MsgType, Message


class CoordinatorAgent(BaseAgent):
    def __init__(self, name: str, inbound: queue.Queue, outbound: queue.Queue, agents: dict):
        super().__init__(name, inbound, outbound)
        self.agents = agents
        self.pending_tasks = {}

    def _route(self, target: str, msg_type: MsgType, payload: dict):
        agent = self.agents.get(target)
        if agent:
            msg = Message(msg_type=msg_type, sender=self.name, receiver=target, payload=payload)
            agent.inbound.put(msg)
        else:
            self.logger.error(f"未知目标Agent: {target}")

    def _handle_alert(self, msg):
        alert_id = msg.msg_id
        self.pending_tasks[alert_id] = {
            "alert": msg.payload, "status": "analyzing",
            "analysis": None, "exec_result": None
        }
        self.logger.info(f"收到告警，创建任务 {alert_id}")
        self._route("Analyzer", MsgType.ANALYSIS_REQUEST, msg.payload)

    def _handle_analysis_result(self, msg):
        original = msg.payload.get("original_alert", {})
        task_id = None
        for tid, task in self.pending_tasks.items():
            if task["status"] == "analyzing":
                task_id = tid
                break
        if not task_id:
            return
        analysis = msg.payload["analysis"]
        self.pending_tasks[task_id]["analysis"] = analysis
        self.pending_tasks[task_id]["status"] = "executing"
        exec_payload = {
            "task_id": task_id,
            "actions": analysis["suggested_actions"],
            "context": {"host": original.get("host", "server-01"),
                        "metric": analysis.get("metric"),
                        "value": analysis.get("value")},
            "alert": original
        }
        self._route("Executor", MsgType.EXEC_CMD, exec_payload)

    def _handle_exec_result(self, msg):
        task_id = msg.payload.get("task_id")
        results = msg.payload.get("results", [])
        all_ok = all(r["success"] for r in results)
        if task_id in self.pending_tasks:
            self.pending_tasks[task_id]["exec_result"] = results
            self.pending_tasks[task_id]["status"] = "resolved" if all_ok else "failed"
            self.logger.info(f"任务 {task_id} 状态: {self.pending_tasks[task_id]['status']}")
        if all_ok:
            self.logger.info("✅ 自动修复全部成功，系统恢复正常")
        else:
            self.logger.warning(f"⚠️ 部分动作失败，需人工介入: {results}")

    def run(self):
        self.logger.info("协调Agent启动，等待消息...")
        while not self._stop_event.is_set():
            try:
                msg = self.inbound.get(timeout=1)
                if msg.msg_type == MsgType.ALERT:
                    self._handle_alert(msg)
                elif msg.msg_type == MsgType.ANALYSIS_RESULT:
                    self._handle_analysis_result(msg)
                elif msg.msg_type == MsgType.EXEC_RESULT:
                    self._handle_exec_result(msg)
            except queue.Empty:
                continue