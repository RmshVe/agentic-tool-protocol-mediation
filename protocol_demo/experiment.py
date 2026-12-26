
from __future__ import annotations
import csv, json, random, time
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Any
from .agent import SimulatedAgentPlanner
from .direct_integration import DirectIntegrationExecutor
from .gateway import ProtocolGateway
from .models import RunResult, TaskScenario
from .registry import build_default_registry
from .scenarios import sample_scenario
from .trace import TraceLogger

def run_experiment(runs_per_architecture: int, seed: int, out_dir: Path) -> Dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    trace_logger = TraceLogger(out_dir/'traces.jsonl')
    rng = random.Random(seed)
    registry = build_default_registry(rng)
    planner = SimulatedAgentPlanner(rng)
    executors = {'direct': DirectIntegrationExecutor(registry, trace_logger), 'protocol_mediated': ProtocolGateway(registry, trace_logger, max_retries=1)}
    results: List[RunResult] = []
    for arch, executor in executors.items():
        for i in range(runs_per_architecture):
            scenario = sample_scenario(rng, i)
            request = planner.build_request(scenario)
            started = time.perf_counter()
            response = executor.invoke(request)
            elapsed = (time.perf_counter() - started) * 1000
            success = planner.is_task_successful(scenario, response.status, response.payload, arch)
            iterations = planner.reasoning_iterations(scenario, response.status)
            results.append(RunResult(f'{arch}_{i:04d}', arch, scenario.task_id, scenario.category, scenario.capability, scenario.failure_mode, success, round(elapsed,3), iterations, response.retries, response.fallback_used, response.status.value, response.error_code, response.trace_id, _notes(arch, scenario, success)))
    paths = _write_outputs(out_dir, results, runs_per_architecture, seed)
    return paths

def _notes(arch: str, scenario: TaskScenario, success: bool) -> str:
    if success: return 'completed'
    if arch == 'protocol_mediated' and scenario.failure_mode == 'schema_mismatch': return 'gateway rejected invalid request before execution'
    if arch == 'protocol_mediated' and scenario.failure_mode in {'timeout','unavailable'}: return 'gateway attempted normalized recovery path'
    if arch == 'direct': return 'raw tool failure or brittle chain exposed to agent'
    return 'failed with normalized status'

def _write_outputs(out_dir: Path, results: List[RunResult], runs_per_architecture: int, seed: int) -> Dict[str, Path]:
    raw = out_dir/'raw_runs.csv'
    with raw.open('w', newline='', encoding='utf-8') as f:
        fieldnames = list(asdict(results[0]).keys())
        w = csv.DictWriter(f, fieldnames=fieldnames); w.writeheader()
        for r in results: w.writerow(asdict(r))
    rows = [asdict(r) for r in results]
    aggregate_rows = []
    for arch in sorted({r['architecture'] for r in rows}):
        subset = [r for r in rows if r['architecture']==arch]
        aggregate_rows.append({'architecture':arch,'runs':len(subset),'success_rate':mean([r['success'] for r in subset]),'avg_latency_ms':mean([r['latency_ms'] for r in subset]),'avg_reasoning_iterations':mean([r['reasoning_iterations'] for r in subset]),'avg_retries':mean([r['retries'] for r in subset]),'fallback_rate':mean([r['fallback_used'] for r in subset])})
    aggregate = out_dir/'aggregate_metrics.csv'; write_dict_csv(aggregate, aggregate_rows)
    category_rows=[]
    for arch in sorted({r['architecture'] for r in rows}):
        for cat in sorted({r['category'] for r in rows}):
            s=[r for r in rows if r['architecture']==arch and r['category']==cat]
            if s: category_rows.append({'architecture':arch,'category':cat,'runs':len(s),'success_rate':mean([r['success'] for r in s]),'avg_latency_ms':mean([r['latency_ms'] for r in s]),'avg_retries':mean([r['retries'] for r in s])})
    category = out_dir/'category_breakdown.csv'; write_dict_csv(category, category_rows)
    failure_rows=[]
    for arch in sorted({r['architecture'] for r in rows}):
        for fm in sorted({r['failure_mode'] or 'none' for r in rows}):
            s=[r for r in rows if r['architecture']==arch and (r['failure_mode'] or 'none')==fm]
            if s: failure_rows.append({'architecture':arch,'failure_mode':fm,'runs':len(s),'success_rate':mean([r['success'] for r in s]),'top_error_codes':';'.join(sorted({str(r['error_code']) for r in s if r['error_code']}))})
    failure = out_dir/'failure_breakdown.csv'; write_dict_csv(failure, failure_rows)
    config = out_dir/'experiment_config.json'
    config.write_text(json.dumps({'runs_per_architecture':runs_per_architecture,'seed':seed,'architectures':['direct','protocol_mediated'],'metrics':['success','latency_ms','reasoning_iterations','retries','fallback_used'],'note':'Offline deterministic reference demo; replace planner with real LLM for live runs.'}, indent=2), encoding='utf-8')
    report = out_dir/'summary_report.md'
    report.write_text(build_report(aggregate_rows, category_rows, failure_rows), encoding='utf-8')
    return {'raw_runs':raw,'aggregate_metrics':aggregate,'category_breakdown':category,'failure_breakdown':failure,'traces':out_dir/'traces.jsonl','config':config,'summary_report':report}

def mean(vals):
    vals = list(vals)
    return round(sum(float(v) for v in vals) / len(vals), 4) if vals else 0

def write_dict_csv(path: Path, rows: List[Dict[str, Any]]):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

def md_table(rows: List[Dict[str, Any]]) -> str:
    if not rows:
        return ''
    headers = list(rows[0].keys())
    out = ['|' + '|'.join(headers) + '|', '|' + '|'.join(['---'] * len(headers)) + '|']
    for r in rows:
        out.append('|' + '|'.join(str(r.get(h, '')) for h in headers) + '|')
    return "\n".join(out)

def build_report(aggregate, category, failure):
    parts = [
        '# Protocol-Mediated Tool Integration Experiment Summary',
        '',
        '## Aggregate Metrics',
        '',
        md_table(aggregate),
        '',
        '## Task Category Breakdown',
        '',
        md_table(category),
        '',
        '## Failure Breakdown',
        '',
        md_table(failure),
        '',
        '## Interpretation',
        '',
        'Protocol mediation improves reliability when schema mismatch, heterogeneous tool errors, unavailable tools, malformed responses, or transient execution errors occur. The gateway creates a testable boundary for validation, routing, normalization, retry/fallback, and tracing.',
        ''
    ]
    return "\n".join(parts)
