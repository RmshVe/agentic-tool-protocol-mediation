
from __future__ import annotations
import random
from typing import List
from .models import TaskScenario

def build_base_scenarios() -> List[TaskScenario]:
    return [
        TaskScenario('search_basic','search','search','Find a summary for protocol-based AI tool integration.', {'query':'protocol based AI tool integration'}, 'result'),
        TaskScenario('retrieve_context','retrieval','retrieve','Retrieve architecture notes from a vector store.', {'query':'gateway validation routing normalization','top_k':3}, 'documents'),
        TaskScenario('db_lookup','database','database_query','Look up metadata for a registry entry.', {'entity':'tool_registry','field':'schema_version'}, 'row'),
        TaskScenario('api_status','api','api_call','Call an external service to check status.', {'resource':'gateway-health','action':'read'}, 'data'),
        TaskScenario('calc_utility','utility','calculate','Calculate a utility metric.', {'a':46.0,'b':2.0,'operation':'multiply'}, 'value'),
        TaskScenario('multi_tool_chain','multi_tool','search','Search and use result in chained reasoning.', {'query':'agentic AI gateway reliability'}, 'result', requires_chain=True),
        TaskScenario('schema_mismatch_missing_query','schema_mismatch','search','Search task with missing query.', {'q':'wrong field'}, 'result', 'schema_mismatch'),
        TaskScenario('schema_mismatch_wrong_type','schema_mismatch','retrieve','Retrieve with top_k wrong type.', {'query':'vector reliability','top_k':'three'}, 'documents', 'schema_mismatch'),
        TaskScenario('transient_timeout','transient_failure','api_call','API times out.', {'resource':'slow-service','action':'read','_failure_mode':'timeout'}, 'data', 'timeout'),
        TaskScenario('tool_unavailable','transient_failure','search','Primary search unavailable.', {'query':'fallback routing','_failure_mode':'unavailable'}, 'result', 'unavailable'),
        TaskScenario('malformed_response','malformed_response','database_query','Malformed database response.', {'entity':'tool','field':'status','_failure_mode':'malformed_response'}, 'row', 'malformed_response'),
        TaskScenario('api_specific_error','api_error','api_call','API-specific error.', {'resource':'billing','action':'read','_failure_mode':'api_error'}, 'data', 'api_error'),
    ]

def sample_scenario(rng: random.Random, run_index: int) -> TaskScenario:
    base = build_base_scenarios()
    weights = [11 if s.category in {'search','retrieval','database','api','utility'} else 9 if s.category=='multi_tool' else 5 for s in base]
    s = rng.choices(base, weights=weights, k=1)[0]
    return TaskScenario(f'{s.task_id}_{run_index:04d}', s.category, s.capability, s.prompt, dict(s.arguments), s.expected_key, s.failure_mode, s.requires_chain)
