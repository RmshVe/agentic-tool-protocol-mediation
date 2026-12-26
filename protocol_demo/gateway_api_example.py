
"""Optional FastAPI API wrapper.

Install separately if needed:
    pip install fastapi uvicorn
    uvicorn protocol_demo.gateway_api_example:app --reload
"""
from __future__ import annotations
import random, uuid
try:
    from fastapi import FastAPI
    from pydantic import BaseModel
except ImportError as exc:
    raise RuntimeError('Install fastapi and pydantic to run the API example.') from exc
from .gateway import ProtocolGateway
from .models import ToolRequest
from .registry import build_default_registry
from .trace import TraceLogger
class GatewayRequest(BaseModel):
    task_id: str
    capability: str
    arguments: dict
    context: dict = {}
    constraints: dict = {}
app = FastAPI(title='Protocol Gateway Reference Demo')
registry = build_default_registry(random.Random(42))
gateway = ProtocolGateway(registry, TraceLogger(), max_retries=1)
@app.post('/invoke')
def invoke_tool(req: GatewayRequest):
    return gateway.invoke(ToolRequest(req.task_id, req.capability, req.arguments, req.context, req.constraints, str(uuid.uuid4())))
