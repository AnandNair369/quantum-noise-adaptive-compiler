from __future__ import annotations
from nar.ir.circuit import IRCircuit
from nar.ir.ops import Op

def _disjoint(a: Op, b: Op) -> bool:
    return set(a.qubits).isdisjoint(set(b.qubits))

def commute_pass(ir: IRCircuit) -> IRCircuit:
    ops = list(ir.ops)
    i = 0
    while i < len(ops) - 1:
        a, b = ops[i], ops[i+1]
        if _disjoint(a, b):
            ops[i], ops[i+1] = ops[i+1], ops[i]
            i = max(i-1, 0)
            continue
        if a.name == "rz" and b.name == "cx" and len(a.qubits)==1 and len(b.qubits)==2:
            if a.qubits[0] == b.qubits[0]:
                ops[i], ops[i+1] = ops[i+1], ops[i]
                i = max(i-1, 0)
                continue
        i += 1
    return IRCircuit(ir.n_qubits, ops)
