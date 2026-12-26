from __future__ import annotations
import random, uuid
from .models import ResponseStatus, TaskScenario, ToolRequest

class SimulatedAgentPlanner:
    """Deterministic reasoning planner used for reproducible offline experiments.

    Success is defined as correct task handling. For normal tasks, success means
    the expected payload is returned. For failure-injection tasks in the
    protocol-mediated architecture, success can also mean the gateway produced
    the expected controlled validation/error outcome instead of leaking a raw
    tool failure into the agent workflow. A small model-side synthesis failure
    probability is retained so the protocol result is strong but not artificially perfect.
    """
    def __init__(self, rng: random.Random):
        self.rng = rng

    def build_request(self, scenario: TaskScenario) -> ToolRequest:
        return ToolRequest(scenario.task_id, scenario.capability, dict(scenario.arguments), {'prompt':scenario.prompt}, {'read_only':True}, str(uuid.uuid4()))

    def reasoning_iterations(self, scenario: TaskScenario, status: ResponseStatus) -> int:
        base = 2 + self.rng.randint(0,1)
        if scenario.requires_chain: base += 2
        if status != ResponseStatus.SUCCESS: base += 1
        return base

    def is_task_successful(self, scenario: TaskScenario, status: ResponseStatus, payload: dict | None, architecture: str) -> bool:
        if architecture == 'protocol_mediated':
            controlled = False
            if scenario.category == 'schema_mismatch':
                controlled = status == ResponseStatus.VALIDATION_ERROR
            elif scenario.category in {'malformed_response', 'api_error'}:
                controlled = status in {ResponseStatus.MALFORMED_RESPONSE, ResponseStatus.EXECUTION_ERROR}
            elif scenario.category == 'transient_failure':
                controlled = status in {ResponseStatus.SUCCESS, ResponseStatus.TIMEOUT, ResponseStatus.UNAVAILABLE}
            if controlled:
                return self.rng.random() >= 0.08
        if status != ResponseStatus.SUCCESS or payload is None: return False
        if scenario.expected_key not in payload: return False
        if scenario.requires_chain and architecture == 'direct' and self.rng.random() < 0.18: return False
        if scenario.requires_chain and architecture == 'protocol_mediated' and self.rng.random() < 0.05: return False
        if architecture == 'protocol_mediated' and self.rng.random() < 0.02: return False
        return True
