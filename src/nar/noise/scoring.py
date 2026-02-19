from __future__ import annotations
import math
from dataclasses import dataclass
from nar.ir.circuit import IRCircuit
from nar.noise.models import NoiseModel

@dataclass(frozen=True)
class ScoreConfig:
    lam_2q: float = 0.05
    mu_depth: float = 0.01

def log_esp(ir: IRCircuit, noise: NoiseModel) -> float:
    s = 0.0
    for op in ir.ops:
        if op.name == "measure":
            s += math.log(max(1.0 - noise.preadout, 1e-12))
        elif len(op.qubits) == 1:
            s += math.log(max(1.0 - noise.p1, 1e-12))
        elif len(op.qubits) == 2:
            p2 = noise.edge_p2(op.qubits[0], op.qubits[1])
            s += math.log(max(1.0 - p2, 1e-12))
    return float(s)

def objective(ir: IRCircuit, noise: NoiseModel, cfg: ScoreConfig) -> float:
    c = ir.counts()
    return log_esp(ir, noise) - cfg.lam_2q * c["n_2q"] - cfg.mu_depth * c["depth"]
