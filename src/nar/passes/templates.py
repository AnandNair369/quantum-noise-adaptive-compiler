from __future__ import annotations
from nar.ir.circuit import IRCircuit
from nar.ir.ops import Op

def template_rewrite(ir: IRCircuit) -> IRCircuit:
    ops = []
    i = 0
    while i < len(ir.ops):
        if i + 2 < len(ir.ops):
            a, b, c = ir.ops[i], ir.ops[i+1], ir.ops[i+2]
            if a.name == "h" and c.name == "h" and a.qubits == b.qubits == c.qubits and len(a.qubits)==1:
                q = a.qubits
                if b.name == "x":
                    ops.append(Op("z", q, ())); i += 3; continue
                if b.name == "z":
                    ops.append(Op("x", q, ())); i += 3; continue
        ops.append(ir.ops[i]); i += 1
    return IRCircuit(ir.n_qubits, ops)
