# main.py
import queue
import time
import logging
from agents.monitor import MonitorAgent
from agents.analyzer import AnalyzerAgent
from agents.executor import ExecutorAgent
from agents.coordinator import CoordinatorAgent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)-12s] %(levelname)-8s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("MultiAgentOps")


def main():
    coord_queue = queue.Queue()
    monitor_inbox = queue.Queue()
    analyzer_inbox = queue.Queue()
    executor_inbox = queue.Queue()

    monitor = MonitorAgent("Monitor", monitor_inbox, coord_queue, 3.0)
    analyzer = AnalyzerAgent("Analyzer", analyzer_inbox, coord_queue)
    executor = ExecutorAgent("Executor", executor_inbox, coord_queue)
    agents_dict = {"Monitor": monitor, "Analyzer": analyzer, "Executor": executor}
    coordinator = CoordinatorAgent("Coordinator", coord_queue, coord_queue, agents_dict)

    logger.info("======== 启动多Agent协同运营自动化系统 ========")
    monitor.start()
    analyzer.start()
    executor.start()
    coordinator.start()

    try:
        run_duration = 30
        logger.info(f"系统将运行 {run_duration} 秒...")
        time.sleep(run_duration)
    except KeyboardInterrupt:
        logger.info("用户中断")
    finally:
        logger.info("正在停止所有Agent...")
        for a in [monitor, analyzer, executor, coordinator]:
            a.stop()
        for a in [monitor, analyzer, executor, coordinator]:
            a.join(timeout=2)
        logger.info("======== 系统已停止 ========")
        for tid, task in coordinator.pending_tasks.items():
            logger.info(f"  任务 {tid}: 告警={task['alert'].get('metric')}, 状态={task['status']}")


if __name__ == "__main__":
    main()