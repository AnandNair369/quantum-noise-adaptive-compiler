from __future__ import annotations
from dataclasses import asdict
from typing import Dict, Any
from nar.backends.qiskit_io import qiskit_to_ir
from nar.noise.models import NoiseModel
from nar.noise.scoring import ScoreConfig, objective, log_esp
from nar.passes.pipeline import run_pipeline, PipelineConfig
from nar.search.greedy import greedy_optimize, GreedyConfig
from nar.search.anneal import anneal_optimize, AnnealConfig
from nar.benchmarks.suite import make_suite

def bench(noise: NoiseModel, scfg: ScoreConfig, gsteps: int, asteps: int, seed: int) -> Dict[str, Any]:
    res: Dict[str, Any] = {"noise": asdict(noise), "score_cfg": asdict(scfg), "benchmarks": []}
    for name, qc in make_suite():
        ir0 = qiskit_to_ir(qc.remove_final_measurements(inplace=False))
        base = run_pipeline(ir0, PipelineConfig(rounds=3))
        base_s = objective(base, noise, scfg)
        g_ir, g_s = greedy_optimize(base, noise, scfg, GreedyConfig(steps=gsteps))
        a_ir, a_s = anneal_optimize(g_ir, noise, scfg, AnnealConfig(steps=asteps, seed=seed))
        res["benchmarks"].append({
            "name": name,
            "baseline": {"score": float(base_s), "counts": base.counts(), "log_esp": float(log_esp(base, noise))},
            "greedy": {"score": float(g_s), "counts": g_ir.counts(), "log_esp": float(log_esp(g_ir, noise))},
            "anneal": {"score": float(a_s), "counts": a_ir.counts(), "log_esp": float(log_esp(a_ir, noise))},
        })
    return res
