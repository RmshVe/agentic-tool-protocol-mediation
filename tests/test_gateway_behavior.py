
import random, uuid
from protocol_demo.gateway import ProtocolGateway
from protocol_demo.models import ResponseStatus, ToolRequest
from protocol_demo.registry import build_default_registry
from protocol_demo.trace import TraceLogger

def make_gateway():
    return ProtocolGateway(build_default_registry(random.Random(42)), TraceLogger(), max_retries=1)

def req(capability, arguments):
    return ToolRequest('test', capability, arguments, {}, {}, str(uuid.uuid4()))

def test_gateway_rejects_schema_mismatch_before_execution():
    response = make_gateway().invoke(req('search', {'q':'wrong field'}))
    assert response.status == ResponseStatus.VALIDATION_ERROR
    assert response.error_code == 'SCHEMA_VALIDATION_FAILED'

def test_gateway_success_for_valid_search():
    response = make_gateway().invoke(req('search', {'query':'agentic AI'}))
    assert response.status == ResponseStatus.SUCCESS
    assert response.payload is not None and 'result' in response.payload

def test_gateway_normalizes_timeout():
    response = make_gateway().invoke(req('api_call', {'resource':'slow','action':'read','_failure_mode':'timeout'}))
    assert response.status in {ResponseStatus.TIMEOUT, ResponseStatus.EXECUTION_ERROR}
    assert response.error_code is not None
    assert response.retries >= 1
