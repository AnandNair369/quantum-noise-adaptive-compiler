from __future__ import annotations
from dataclasses import dataclass
from nar.ir.circuit import IRCircuit
from nar.passes.simplify import simplify
from nar.passes.commute import commute_pass
from nar.passes.templates import template_rewrite

@dataclass(frozen=True)
class PipelineConfig:
    rounds: int = 3

def run_pipeline(ir: IRCircuit, cfg: PipelineConfig = PipelineConfig()) -> IRCircuit:
    cur = ir
    for _ in range(cfg.rounds):
        cur = simplify(cur)
        cur = commute_pass(cur)
        cur = simplify(cur)
        cur = template_rewrite(cur)
        cur = simplify(cur)
    return cur
