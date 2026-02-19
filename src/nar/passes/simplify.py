from __future__ import annotations
from nar.ir.circuit import IRCircuit
from nar.ir.ops import Op, merge_rotation, is_identity_rotation

CANCEL_PAIRS = {
    ("x","x"), ("y","y"), ("z","z"), ("h","h"), ("sx","sxdg"), ("sxdg","sx")
}

def simplify(ir: IRCircuit) -> IRCircuit:
    ops = []
    for op in ir.ops:
        ops.append(op)
        changed = True
        while changed:
            changed = False
            if len(ops) >= 2:
                a, b = ops[-2], ops[-1]
                if a.qubits == b.qubits and (a.name, b.name) in CANCEL_PAIRS:
                    ops.pop(); ops.pop(); changed = True; continue
                if a.name == "cx" and b.name == "cx" and a.qubits == b.qubits:
                    ops.pop(); ops.pop(); changed = True; continue
                if a.qubits == b.qubits and a.name == b.name and a.name in {"rx","ry","rz"}:
                    ang = merge_rotation(a.name, a.params[0], b.params[0])
                    ops.pop(); ops.pop()
                    if not is_identity_rotation(a.name, ang):
                        ops.append(Op(a.name, a.qubits, (ang,)))
                    changed = True; continue
            if ops and ops[-1].name in {"rx","ry","rz"} and is_identity_rotation(ops[-1].name, ops[-1].params[0]):
                ops.pop(); changed = True
    return IRCircuit(ir.n_qubits, ops)
