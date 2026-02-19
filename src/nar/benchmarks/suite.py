from __future__ import annotations
from typing import List, Tuple
import random
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFT

def bernstein_vazirani(n: int, secret: str) -> QuantumCircuit:
    qc = QuantumCircuit(n+1, n)
    qc.x(n); qc.h(n)
    for i in range(n):
        qc.h(i)
    for i, bit in enumerate(secret):
        if bit == "1":
            qc.cx(i, n)
    for i in range(n):
        qc.h(i)
        qc.measure(i, i)
    return qc

def small_qft(n: int) -> QuantumCircuit:
    qc = QuantumCircuit(n, n)
    qc.compose(QFT(n, do_swaps=False), inplace=True)
    qc.measure(range(n), range(n))
    return qc

def random_cliffordish(n: int, depth: int, seed: int = 0) -> QuantumCircuit:
    rng = random.Random(seed)
    qc = QuantumCircuit(n, n)
    oneq = ["h","x","z","sx"]
    for _ in range(depth):
        for q in range(n):
            getattr(qc, rng.choice(oneq))(q)
        for q in range(n-1):
            if rng.random() < 0.4:
                qc.cx(q, q+1)
    qc.measure(range(n), range(n))
    return qc

def make_suite() -> List[Tuple[str, QuantumCircuit]]:
    return [
        ("bv_4", bernstein_vazirani(4, "1011")),
        ("qft_4", small_qft(4)),
        ("rand_5_d12", random_cliffordish(5, 12, seed=1)),
        ("rand_6_d10", random_cliffordish(6, 10, seed=2)),
    ]
