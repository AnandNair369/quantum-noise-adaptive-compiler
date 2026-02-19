from __future__ import annotations
import json
from pathlib import Path

def to_md(json_path: str, md_path: str) -> None:
    data = json.loads(Path(json_path).read_text(encoding="utf-8"))
    lines = []
    lines.append("# NAR Benchmark Report\n\n")
    lines.append("## Noise model\n")
    lines.append("```json\n" + json.dumps(data["noise"], indent=2) + "\n```\n\n")
    lines.append("## Results\n")
    lines.append("| Circuit | Baseline score | Greedy score | Anneal score | Baseline 2Q | Anneal 2Q | Baseline depth | Anneal depth |\n")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|\n")
    for b in data["benchmarks"]:
        bc = b["baseline"]["counts"]; ac = b["anneal"]["counts"]
        lines.append(f"| `{b['name']}` | {b['baseline']['score']:.4f} | {b['greedy']['score']:.4f} | {b['anneal']['score']:.4f} | {bc['n_2q']} | {ac['n_2q']} | {bc['depth']} | {ac['depth']} |\n")
    Path(md_path).write_text(''.join(lines), encoding='utf-8')
