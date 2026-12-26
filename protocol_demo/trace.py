from __future__ import annotations
import json, time
from pathlib import Path
from typing import Any, Dict, List, Optional

class TraceLogger:
    def __init__(self, trace_path: Optional[Path] = None):
        self.trace_path = trace_path
        self.events: List[Dict[str, Any]] = []
        if trace_path:
            trace_path.parent.mkdir(parents=True, exist_ok=True)
            trace_path.write_text('', encoding='utf-8')

    def record(self, trace_id: str, event_type: str, **kwargs: Any) -> None:
        event = {'ts': round(time.time(), 6), 'trace_id': trace_id, 'event_type': event_type, **kwargs}
        self.events.append(event)
        if self.trace_path:
            with self.trace_path.open('a', encoding='utf-8') as f:
                f.write(json.dumps(event, default=str) + "\n")
