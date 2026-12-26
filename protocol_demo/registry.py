
from __future__ import annotations
import random
from typing import Dict, Iterable, List
from .models import ToolMetadata, ToolStatus
from .tools import BaseTool, SearchTool, VectorRetrievalTool, DatabaseQueryTool, RestApiTool, CalculatorTool

class ToolRegistry:
    def __init__(self, rng: random.Random):
        self.rng = rng
        self._metadata: Dict[str, ToolMetadata] = {}
        self._tools: Dict[str, BaseTool] = {}

    def register(self, metadata: ToolMetadata, tool: BaseTool) -> None:
        self._metadata[metadata.tool_id] = metadata
        self._tools[metadata.tool_id] = tool

    def candidates(self, capability: str) -> List[ToolMetadata]:
        return [m for m in self._metadata.values() if m.capability == capability and m.status != ToolStatus.DISABLED]

    def tool(self, tool_id: str) -> BaseTool:
        return self._tools[tool_id]

    def all_metadata(self) -> Iterable[ToolMetadata]:
        return self._metadata.values()

def build_default_registry(rng: random.Random) -> ToolRegistry:
    r = ToolRegistry(rng)
    specs = [
        (ToolMetadata('search.primary','Search Service Tool','search',{'query': str},{'result': str,'source': str,'confidence': float},'mock://search/primary',priority=1,observed_latency_ms=70), SearchTool),
        (ToolMetadata('search.fallback','Fallback Search Tool','search',{'query': str},{'result': str,'source': str,'confidence': float},'mock://search/fallback',priority=2,observed_latency_ms=90,is_fallback=True), SearchTool),
        (ToolMetadata('vector.chroma','Vector Retrieval Tool','retrieve',{'query': str,'top_k': int},{'documents': list,'score': float},'mock://vector/chroma',priority=1,observed_latency_ms=85), VectorRetrievalTool),
        (ToolMetadata('db.structured','Database Query Tool','database_query',{'entity': str,'field': str},{'row': dict,'row_count': int},'mock://db/query',priority=1,observed_latency_ms=60), DatabaseQueryTool),
        (ToolMetadata('api.enterprise','Enterprise API Tool','api_call',{'resource': str,'action': str},{'resource': str,'action': str,'status': str,'data': dict},'mock://api/enterprise',priority=1,observed_latency_ms=80), RestApiTool),
        (ToolMetadata('calc.utility','Calculation Tool','calculate',{'a': float,'b': float,'operation': str},{'value': float,'operation': str},'mock://calculator',priority=1,observed_latency_ms=20), CalculatorTool),
    ]
    for md, cls in specs:
        r.register(md, cls(md, rng))
    return r
