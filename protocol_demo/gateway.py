
from __future__ import annotations
import time
from typing import Any, Dict, List, Tuple
from .models import ResponseStatus, ToolMetadata, ToolRequest, ToolResponse, ToolStatus
from .registry import ToolRegistry
from .tools import MalformedToolResponse, ToolExecutionError, ToolTimeoutError, ToolUnavailableError
from .trace import TraceLogger

class ProtocolGateway:
    def __init__(self, registry: ToolRegistry, trace_logger: TraceLogger, max_retries: int = 1):
        self.registry = registry
        self.trace_logger = trace_logger
        self.max_retries = max_retries

    def invoke(self, request: ToolRequest) -> ToolResponse:
        self.trace_logger.record(request.trace_id, 'gateway_request_received', task_id=request.task_id, capability=request.capability)
        candidates = self.registry.candidates(request.capability)
        if not candidates:
            return self._error(request, ResponseStatus.UNAVAILABLE, 'NO_COMPATIBLE_TOOL')
        valid = []
        for c in candidates:
            ok, _ = self._validate_arguments(c.input_schema, request.arguments)
            if ok: valid.append(c)
        if not valid:
            self.trace_logger.record(request.trace_id, 'gateway_validation_rejected')
            return self._error(request, ResponseStatus.VALIDATION_ERROR, 'SCHEMA_VALIDATION_FAILED')
        valid = sorted(valid, key=self._routing_score)
        last = None; retries = 0
        for idx, c in enumerate(valid):
            tool = self.registry.tool(c.tool_id)
            attempt = 0
            while attempt <= self.max_retries:
                started = time.perf_counter()
                try:
                    self.trace_logger.record(request.trace_id, 'tool_invocation_started', tool_id=c.tool_id, attempt=attempt)
                    resp = tool.invoke(request.arguments, request.trace_id)
                    self._validate_output(c.output_schema, resp)
                    resp.retries = retries
                    resp.fallback_used = idx > 0
                    self.trace_logger.record(request.trace_id, 'tool_invocation_succeeded', tool_id=c.tool_id, retries=retries, fallback_used=resp.fallback_used)
                    return resp
                except ToolTimeoutError as exc:
                    retries += 1; last = self._exception_response(request, c, ResponseStatus.TIMEOUT, 'TIMEOUT', exc, started, retries, idx>0)
                except ToolUnavailableError as exc:
                    retries += 1; last = self._exception_response(request, c, ResponseStatus.UNAVAILABLE, 'TOOL_UNAVAILABLE', exc, started, retries, idx>0); break
                except MalformedToolResponse as exc:
                    retries += 1; last = self._exception_response(request, c, ResponseStatus.MALFORMED_RESPONSE, 'MALFORMED_RESPONSE', exc, started, retries, idx>0)
                except ToolExecutionError as exc:
                    retries += 1; last = self._exception_response(request, c, ResponseStatus.EXECUTION_ERROR, 'TOOL_EXECUTION_ERROR', exc, started, retries, idx>0); break
                attempt += 1
        if last: return last
        return self._error(request, ResponseStatus.EXECUTION_ERROR, 'UNKNOWN_GATEWAY_FAILURE')

    def _validate_arguments(self, schema: Dict[str,type], args: Dict[str,Any]) -> Tuple[bool,str]:
        for k,t in schema.items():
            if k not in args: return False, f'missing {k}'
            if not isinstance(args[k], t):
                if t is float and isinstance(args[k], (int,float)): continue
                return False, f'bad type for {k}'
        return True, 'ok'

    def _validate_output(self, schema: Dict[str,type], resp: ToolResponse) -> None:
        if resp.payload is None: raise MalformedToolResponse('missing payload')
        for k,t in schema.items():
            if k not in resp.payload: raise MalformedToolResponse(f'missing output {k}')
            if not isinstance(resp.payload[k], t):
                if t is float and isinstance(resp.payload[k], (int,float)): continue
                raise MalformedToolResponse(f'bad output type {k}')

    def _routing_score(self, m: ToolMetadata) -> float:
        return (0 if m.status == ToolStatus.AVAILABLE else 100) + m.priority*10 + m.observed_latency_ms/10 + (10 if m.is_fallback else 0)

    def _exception_response(self, request, c, status, code, exc, started, retries, fallback_used):
        latency_ms = (time.perf_counter()-started)*1000
        self.trace_logger.record(request.trace_id, 'tool_invocation_failed', tool_id=c.tool_id, status=status.value, error_code=code, retries=retries, fallback_used=fallback_used, raw_error=str(exc))
        return ToolResponse(status, None, code, latency_ms, request.trace_id, c.tool_id, retries, fallback_used, str(exc))

    def _error(self, request, status, code):
        return ToolResponse(status, None, code, 0.0, request.trace_id)
