from __future__ import annotations
import argparse, json
from pathlib import Path

from nar.backends.qiskit_io import load_qasm, save_qasm, qiskit_to_ir, ir_to_qiskit
from nar.noise.models import NoiseModel
from nar.noise.scoring import ScoreConfig, objective
from nar.passes.pipeline import run_pipeline, PipelineConfig
from nar.search.greedy import greedy_optimize, GreedyConfig
from nar.search.anneal import anneal_optimize, AnnealConfig
from nar.benchmarks.run import bench
from nar.report.make_report import to_md

def main():
    p = argparse.ArgumentParser(prog="nar", description="Noise-Adaptive Rewriter (custom IR + greedy + anneal)")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("rewrite", help="rewrite a QASM circuit under a noise model")
    r.add_argument("qasm", type=str)
    r.add_argument("--out", type=str, required=True)
    r.add_argument("--p1", type=float, default=1e-3)
    r.add_argument("--p2", type=float, default=1e-2)
    r.add_argument("--preadout", type=float, default=2e-2)
    r.add_argument("--edge-noise-json", type=str, default=None, help="Optional: JSON mapping like {'0-1':0.02,'1-2':0.015}")
    r.add_argument("--lam-2q", type=float, default=0.05)
    r.add_argument("--mu-depth", type=float, default=0.01)
    r.add_argument("--greedy-steps", type=int, default=300)
    r.add_argument("--anneal-steps", type=int, default=800)
    r.add_argument("--seed", type=int, default=0)

    b = sub.add_parser("bench", help="run benchmark suite and generate a report")
    b.add_argument("--out", type=str, default="results/bench.json")
    b.add_argument("--report", type=str, default="results/REPORT.md")
    b.add_argument("--p1", type=float, default=1e-3)
    b.add_argument("--p2", type=float, default=1e-2)
    b.add_argument("--preadout", type=float, default=2e-2)
    b.add_argument("--lam-2q", type=float, default=0.05)
    b.add_argument("--mu-depth", type=float, default=0.01)
    b.add_argument("--greedy-steps", type=int, default=200)
    b.add_argument("--anneal-steps", type=int, default=600)
    b.add_argument("--seed", type=int, default=0)

    args = p.parse_args()

    if args.cmd == "rewrite":
        p2_edges = None
        if args.edge_noise_json:
            raw = json.loads(Path(args.edge_noise_json).read_text(encoding="utf-8")) if Path(args.edge_noise_json).exists() else json.loads(args.edge_noise_json)
            p2_edges = {}
            for k, v in raw.items():
                a, b = k.split("-", 1)
                p2_edges[(int(a), int(b))] = float(v)

        noise = NoiseModel(p1=args.p1, p2=args.p2, preadout=args.preadout, p2_edges=p2_edges)
        scfg = ScoreConfig(lam_2q=args.lam_2q, mu_depth=args.mu_depth)

        qc = load_qasm(args.qasm)
        ir0 = qiskit_to_ir(qc.remove_final_measurements(inplace=False))
        base = run_pipeline(ir0, PipelineConfig(rounds=3))
        base_s = objective(base, noise, scfg)

        g_ir, g_s = greedy_optimize(base, noise, scfg, GreedyConfig(steps=args.greedy_steps))
        a_ir, a_s = anneal_optimize(g_ir, noise, scfg, AnnealConfig(steps=args.anneal_steps, seed=args.seed))

        out_qc = ir_to_qiskit(a_ir)
        save_qasm(out_qc, args.out)

        print("Baseline:", base.counts(), "score=", round(base_s, 6))
        print("Greedy  :", g_ir.counts(), "score=", round(g_s, 6))
        print("Anneal  :", a_ir.counts(), "score=", round(a_s, 6))
        print("Wrote:", args.out)

    elif args.cmd == "bench":
        noise = NoiseModel(p1=args.p1, p2=args.p2, preadout=args.preadout)
        scfg = ScoreConfig(lam_2q=args.lam_2q, mu_depth=args.mu_depth)
        res = bench(noise, scfg, args.greedy_steps, args.anneal_steps, args.seed)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(res, indent=2), encoding="utf-8")
        to_md(args.out, args.report)
        print("Wrote:", args.out)
        print("Wrote:", args.report)
