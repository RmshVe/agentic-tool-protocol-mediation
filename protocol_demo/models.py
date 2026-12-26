
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Optional

class ToolStatus(str, Enum):
    AVAILABLE = 'available'
    DEGRADED = 'degraded'
    DISABLED = 'disabled'

class ResponseStatus(str, Enum):
    SUCCESS = 'success'
    VALIDATION_ERROR = 'validation_error'
    TIMEOUT = 'timeout'
    UNAVAILABLE = 'unavailable'
    MALFORMED_RESPONSE = 'malformed_response'
    EXECUTION_ERROR = 'execution_error'

@dataclass(frozen=True)
class ToolMetadata:
    tool_id: str
    name: str
    capability: str
    input_schema: Dict[str, type]
    output_schema: Dict[str, type]
    endpoint: str
    auth_policy: str = 'default'
    status: ToolStatus = ToolStatus.AVAILABLE
    priority: int = 1
    observed_latency_ms: float = 50.0
    is_fallback: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ToolRequest:
    task_id: str
    capability: str
    arguments: Dict[str, Any]
    context: Dict[str, Any]
    constraints: Dict[str, Any]
    trace_id: str

@dataclass
class ToolResponse:
    status: ResponseStatus
    payload: Optional[Dict[str, Any]]
    error_code: Optional[str]
    latency_ms: float
    trace_id: str
    tool_id: Optional[str] = None
    retries: int = 0
    fallback_used: bool = False
    raw_error: Optional[str] = None

@dataclass
class TaskScenario:
    task_id: str
    category: str
    capability: str
    prompt: str
    arguments: Dict[str, Any]
    expected_key: str
    failure_mode: Optional[str] = None
    requires_chain: bool = False

@dataclass
class RunResult:
    run_id: str
    architecture: str
    task_id: str
    category: str
    capability: str
    failure_mode: Optional[str]
    success: bool
    latency_ms: float
    reasoning_iterations: int
    retries: int
    fallback_used: bool
    status: str
    error_code: Optional[str]
    trace_id: str
    notes: str
