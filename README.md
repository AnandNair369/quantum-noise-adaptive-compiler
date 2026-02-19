# NAR — Noise‑Adaptive Quantum Circuit Rewriter (Qiskit + Custom IR)

NAR is a **compiler‑style** rewrite engine that optimizes quantum circuits for **expected success probability under a noise model**, not just gate count.
It uses a **custom intermediate representation (IR)**, a pass pipeline (simplify/commute/templates), and **greedy + simulated annealing** search.

## Why this matters
On NISQ hardware, **noise dominates** (especially 2‑qubit gates and readout). Two logically equivalent circuits can have very different success probabilities.
NAR treats circuit rewriting as a **noise‑aware optimization problem**.

## Features
- ✅ Custom IR (compiler architecture: IR + passes + search)
- ✅ Rewrite passes:
  - algebraic simplification (cancellation, rotation merging)
  - safe commutation (e.g., `RZ(control)` through `CX`)
  - small template rewrites (`H X H → Z`, `H Z H → X`)
- ✅ Noise objective (ESP proxy) with:
  - global 1Q / 2Q / readout error rates
  - optional **per‑edge 2Q** error rates (hardware‑aware)
- ✅ Search:
  - greedy local improvement
  - simulated annealing (escape local minima)
- ✅ QASM import/export (OpenQASM 2 via Qiskit)
- ✅ Benchmark runner + Markdown report

---

## Install

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e .
```

---

## Quick start

Rewrite a circuit:

```bash
nar rewrite examples/bv_4.qasm --out results/bv_4_rewritten.qasm \
  --p1 0.001 --p2 0.01 --preadout 0.02 \
  --greedy-steps 300 --anneal-steps 800
```

Run the benchmark suite:

```bash
nar bench --out results/bench.json --report results/REPORT.md \
  --p1 0.001 --p2 0.01 --preadout 0.02
```

---

## Objective (ESP proxy)

\[
ESP(C)\approx (1-p_1)^{N_{1Q}}(1-p_2)^{N_{2Q}}(1-p_r)^{N_{meas}}
\]

Optimized objective:

\[
J(C)=\log(ESP(C))-\lambda \cdot N_{2Q}-\mu \cdot depth(C)
\]

---

## Interview talking points (Quantum Software / Compiler / QML systems)
- Noise‑aware objective, not just gate count
- Custom IR + correctness‑preserving passes
- Greedy vs anneal ablations
- Per‑edge 2Q rates (hardware‑aware scoring)

MIT License.
