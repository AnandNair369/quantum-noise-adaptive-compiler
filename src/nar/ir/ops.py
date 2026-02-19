from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
import math

@dataclass(frozen=True)
class Op:
    name: str
    qubits: Tuple[int, ...]
    params: Tuple[float, ...] = ()

def _angle_norm(a: float) -> float:
    twopi = 2.0 * math.pi
    return float((a + math.pi) % twopi - math.pi)

def merge_rotation(name: str, a: float, b: float) -> float:
    if name not in {"rz","ry","rx"}:
        raise ValueError("merge_rotation supports only rx/ry/rz")
    return _angle_norm(a + b)

def is_identity_rotation(name: str, a: float, eps: float = 1e-12) -> bool:
    if name not in {"rz","ry","rx"}:
        return False
    return abs(_angle_norm(a)) < eps
