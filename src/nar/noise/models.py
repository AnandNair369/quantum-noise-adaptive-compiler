from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Tuple, Optional

@dataclass(frozen=True)
class NoiseModel:
    p1: float = 1e-3
    p2: float = 1e-2
    preadout: float = 2e-2
    p2_edges: Optional[Dict[Tuple[int,int], float]] = None

    def edge_p2(self, q0: int, q1: int) -> float:
        if not self.p2_edges:
            return float(self.p2)
        if (q0,q1) in self.p2_edges:
            return float(self.p2_edges[(q0,q1)])
        if (q1,q0) in self.p2_edges:
            return float(self.p2_edges[(q1,q0)])
        return float(self.p2)
