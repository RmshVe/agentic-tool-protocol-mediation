
from __future__ import annotations
import time
from .models import ResponseStatus, ToolRequest, ToolResponse
from .registry import ToolRegistry
from .tools import MalformedToolResponse, ToolExecutionError, ToolTimeoutError, ToolUnavailableError
from .trace import TraceLogger

class DirectIntegrationExecutor:
    def __init__(self, registry: ToolRegistry, trace_logger: TraceLogger):
        self.registry = registry
        self.trace_logger = trace_logger

    def invoke(self, request: ToolRequest) -> ToolResponse:
        self.trace_logger.record(request.trace_id, 'direct_request_received', task_id=request.task_id, capability=request.capability)
        candidates = self.registry.candidates(request.capability)
        if not candidates:
            return ToolResponse(ResponseStatus.UNAVAILABLE, None, 'NO_REGISTERED_TOOL', 0.0, request.trace_id)
        selected = sorted(candidates, key=lambda m: m.priority)[0]
        tool = self.registry.tool(selected.tool_id)
        started = time.perf_counter()
        try:
            resp = tool.invoke(request.arguments, request.trace_id)
            self.trace_logger.record(request.trace_id, 'direct_tool_succeeded', tool_id=selected.tool_id)
            return resp
        except KeyError as exc: return self._err(request, selected.tool_id, started, 'RAW_KEY_ERROR', exc)
        except TypeError as exc: return self._err(request, selected.tool_id, started, 'RAW_TYPE_ERROR', exc)
        except ToolTimeoutError as exc: return self._err(request, selected.tool_id, started, 'RAW_TIMEOUT', exc, ResponseStatus.TIMEOUT)
        except ToolUnavailableError as exc: return self._err(request, selected.tool_id, started, 'RAW_UNAVAILABLE', exc, ResponseStatus.UNAVAILABLE)
        except MalformedToolResponse as exc: return self._err(request, selected.tool_id, started, 'RAW_MALFORMED_RESPONSE', exc, ResponseStatus.MALFORMED_RESPONSE)
        except ToolExecutionError as exc: return self._err(request, selected.tool_id, started, 'RAW_TOOL_ERROR', exc, ResponseStatus.EXECUTION_ERROR)
        except Exception as exc: return self._err(request, selected.tool_id, started, 'RAW_UNKNOWN_ERROR', exc, ResponseStatus.EXECUTION_ERROR)

    def _err(self, request, tool_id, started, code, exc, status=ResponseStatus.EXECUTION_ERROR):
        latency_ms=(time.perf_counter()-started)*1000
        self.trace_logger.record(request.trace_id, 'direct_tool_failed', tool_id=tool_id, error_code=code, raw_error=str(exc))
        return ToolResponse(status, None, code, latency_ms, request.trace_id, tool_id, raw_error=str(exc))
