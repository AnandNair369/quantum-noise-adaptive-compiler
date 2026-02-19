from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict
from .ops import Op

@dataclass
class IRCircuit:
    n_qubits: int
    ops: List[Op]

    def copy(self) -> "IRCircuit":
        return IRCircuit(self.n_qubits, list(self.ops))

    def depth_approx(self) -> int:
        layers = [0] * self.n_qubits
        depth = 0
        for op in self.ops:
            if op.name == "measure":
                continue
            qs = op.qubits
            t = max(layers[q] for q in qs) + 1
            for q in qs:
                layers[q] = t
            depth = max(depth, t)
        return int(depth)

    def counts(self) -> Dict[str, int]:
        n1 = n2 = meas = 0
        for op in self.ops:
            if op.name == "measure":
                meas += 1
            elif len(op.qubits) == 1:
                n1 += 1
            elif len(op.qubits) == 2:
                n2 += 1
        return {"n_1q": n1, "n_2q": n2, "n_meas": meas, "depth": self.depth_approx(), "size": len(self.ops)}
