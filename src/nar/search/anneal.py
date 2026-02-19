from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
import math, random
from nar.ir.circuit import IRCircuit
from nar.noise.models import NoiseModel
from nar.noise.scoring import ScoreConfig, objective
from nar.passes.pipeline import run_pipeline, PipelineConfig
from nar.search.neighbors import random_swap_neighbor

@dataclass(frozen=True)
class AnnealConfig:
    steps: int = 800
    t0: float = 1.0
    tmin: float = 1e-3
    pipeline_rounds: int = 2
    seed: int = 0

def anneal_optimize(ir: IRCircuit, noise: NoiseModel, scfg: ScoreConfig, acfg: AnnealConfig) -> Tuple[IRCircuit, float]:
    rng = random.Random(acfg.seed)
    cur = run_pipeline(ir, PipelineConfig(rounds=acfg.pipeline_rounds))
    cur_s = objective(cur, noise, scfg)
    best, best_s = cur, cur_s
    for k in range(1, acfg.steps + 1):
        t = max(acfg.tmin, acfg.t0 * (acfg.tmin/acfg.t0) ** (k/acfg.steps))
        neigh = random_swap_neighbor(cur, rng)
        neigh = run_pipeline(neigh, PipelineConfig(rounds=acfg.pipeline_rounds))
        s = objective(neigh, noise, scfg)
        if s > cur_s:
            cur, cur_s = neigh, s
        else:
            if rng.random() < math.exp((s-cur_s)/max(t, 1e-12)):
                cur, cur_s = neigh, s
        if cur_s > best_s:
            best, best_s = cur, cur_s
    return best, float(best_s)
