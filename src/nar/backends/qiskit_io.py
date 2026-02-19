from __future__ import annotations
from typing import Dict, Tuple, Optional
from qiskit import QuantumCircuit
from qiskit.qasm2 import dumps as qasm2_dumps, loads as qasm2_loads

from nar.ir.circuit import IRCircuit
from nar.ir.ops import Op

SUPPORTED_1Q = {"x","y","z","h","sx","sxdg","rx","ry","rz"}
SUPPORTED_2Q = {"cx","cz","swap"}

def load_qasm(path: str) -> QuantumCircuit:
    with open(path, "r", encoding="utf-8") as f:
        return qasm2_loads(f.read())

def save_qasm(circ: QuantumCircuit, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(qasm2_dumps(circ))

def qiskit_to_ir(circ: QuantumCircuit) -> IRCircuit:
    n = circ.num_qubits
    ops = []
    for inst, qargs, cargs in circ.data:
        name = inst.name
        if name == "measure":
            q = circ.find_bit(qargs[0]).index
            ops.append(Op("measure", (q,), ()))
            continue
        if name in SUPPORTED_1Q:
            q = circ.find_bit(qargs[0]).index
            params = tuple(float(p) for p in inst.params) if inst.params else ()
            ops.append(Op(name, (q,), params))
        elif name in SUPPORTED_2Q:
            q0 = circ.find_bit(qargs[0]).index
            q1 = circ.find_bit(qargs[1]).index
            ops.append(Op(name, (q0, q1), ()))
        elif name == "barrier":
            continue
        else:
            raise ValueError(f"Unsupported instruction for IR conversion: {name}. Consider decomposing/transpiling first.")
    return IRCircuit(n, ops)

def ir_to_qiskit(ir: IRCircuit) -> QuantumCircuit:
    qc = QuantumCircuit(ir.n_qubits)
    for op in ir.ops:
        if op.name == "measure":
            qc.measure_all()
            break
        if op.name in {"rx","ry","rz"}:
            getattr(qc, op.name)(op.params[0], op.qubits[0])
        elif op.name in {"x","y","z","h","sx","sxdg"}:
            getattr(qc, op.name)(op.qubits[0])
        elif op.name in {"cx","cz","swap"}:
            getattr(qc, op.name)(op.qubits[0], op.qubits[1])
        else:
            raise ValueError(f"Unsupported IR op: {op.name}")
    return qc
