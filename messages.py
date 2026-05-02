# messages.py
import uuid
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict


class MsgType(Enum):
    ALERT = "alert"
    ANALYSIS_REQUEST = "analysis_req"
    ANALYSIS_RESULT = "analysis_res"
    EXEC_CMD = "exec_cmd"
    EXEC_RESULT = "exec_result"
    SYSTEM_CMD = "system_cmd"


@dataclass
class Message:
    msg_id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    msg_type: MsgType = MsgType.ALERT
    sender: str = ""
    receiver: str = ""
    payload: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)