
from __future__ import annotations
import random, time
from typing import Any, Dict
from .models import ResponseStatus, ToolMetadata, ToolResponse

class ToolExecutionError(Exception): pass
class ToolTimeoutError(Exception): pass
class ToolUnavailableError(Exception): pass
class MalformedToolResponse(Exception): pass

class BaseTool:
    def __init__(self, metadata: ToolMetadata, rng: random.Random):
        self.metadata = metadata
        self.rng = rng

    def invoke(self, arguments: Dict[str, Any], trace_id: str) -> ToolResponse:
        started = time.perf_counter()
        time.sleep(self.rng.uniform(0.0005, 0.003))
        self._inject_failure(arguments)
        payload = self._execute(arguments)
        return ToolResponse(ResponseStatus.SUCCESS, payload, None, (time.perf_counter()-started)*1000, trace_id, self.metadata.tool_id)

    def _inject_failure(self, arguments: Dict[str, Any]) -> None:
        mode = arguments.get('_failure_mode')
        if mode == 'timeout': raise ToolTimeoutError('simulated timeout')
        if mode == 'unavailable': raise ToolUnavailableError('simulated unavailable tool')
        if mode == 'malformed_response': raise MalformedToolResponse('simulated malformed response')
        if mode == 'api_error': raise ToolExecutionError('simulated API-specific error')

    def _execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

class SearchTool(BaseTool):
    def _execute(self, arguments):
        q = arguments['query']
        return {'result': f"Search result for '{q}'", 'source': 'mock_search_index', 'confidence': 0.91}

class VectorRetrievalTool(BaseTool):
    def _execute(self, arguments):
        q = arguments['query']; top_k = int(arguments.get('top_k', 3))
        return {'documents': [f'doc_{i}_for_{q}' for i in range(1, top_k+1)], 'score': 0.87}

class DatabaseQueryTool(BaseTool):
    def _execute(self, arguments):
        e = arguments['entity']; field = arguments['field']
        return {'row': {'entity': e, field: f'value_for_{e}_{field}'}, 'row_count': 1}

class RestApiTool(BaseTool):
    def _execute(self, arguments):
        r = arguments['resource']; a = arguments.get('action', 'read')
        return {'resource': r, 'action': a, 'status': 'ok', 'data': {'message': f'{a} completed for {r}'}}

class CalculatorTool(BaseTool):
    def _execute(self, arguments):
        a=float(arguments['a']); b=float(arguments['b']); op=arguments.get('operation','add')
        if op == 'add': value = a+b
        elif op == 'multiply': value = a*b
        else: raise ToolExecutionError(f'unsupported operation: {op}')
        return {'value': value, 'operation': op}
