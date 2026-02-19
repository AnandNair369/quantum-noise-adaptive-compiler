from __future__ import annotations
import random
from nar.ir.circuit import IRCircuit

def random_swap_neighbor(ir: IRCircuit, rng: random.Random) -> IRCircuit:
    if len(ir.ops) < 2:
        return ir.copy()
    i = rng.randrange(0, len(ir.ops)-1)
    ops = list(ir.ops)
    ops[i], ops[i+1] = ops[i+1], ops[i]
    return IRCircuit(ir.n_qubits, ops)
