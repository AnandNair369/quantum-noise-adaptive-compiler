from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
from nar.ir.circuit import IRCircuit
from nar.noise.models import NoiseModel
from nar.noise.scoring import ScoreConfig, objective
from nar.passes.pipeline import run_pipeline, PipelineConfig

@dataclass(frozen=True)
class GreedyConfig:
    steps: int = 300
    pipeline_rounds: int = 3

def greedy_optimize(ir: IRCircuit, noise: NoiseModel, scfg: ScoreConfig, gcfg: GreedyConfig) -> Tuple[IRCircuit, float]:
    cur = run_pipeline(ir, PipelineConfig(rounds=gcfg.pipeline_rounds))
    best = objective(cur, noise, scfg)
    for _ in range(gcfg.steps):
        cand = run_pipeline(cur, PipelineConfig(rounds=gcfg.pipeline_rounds))
        s = objective(cand, noise, scfg)
        if s > best + 1e-12:
            cur, best = cand, s
        else:
            break
    return cur, float(best)
