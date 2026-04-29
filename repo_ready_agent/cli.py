from __future__ import annotations
import argparse
from pathlib import Path
from .generator import write_outputs
from .llm import summarize_with_llm
from .scanner import CodeScanner

def main() -> None:
    parser = argparse.ArgumentParser(prog="repo-ready-agent")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("scan", "init"):
        p = subparsers.add_parser(name)
        p.add_argument("project_root")
        p.add_argument("--out", default="release_report")
        p.add_argument("--llm", action="store_true")
    args = parser.parse_args()
    project_root = Path(args.project_root).resolve()
    out_dir = Path(args.out).resolve()
    findings = CodeScanner(project_root).scan()
    write_outputs(project_root, out_dir, findings)
    print(f"[RepoReady-Agent] Findings: {len(findings)}")
    print(f"[RepoReady-Agent] Report: {out_dir / 'report.md'}")
    if args.llm:
        summary = summarize_with_llm(findings)
        (out_dir / "llm_summary.md").write_text(summary, encoding="utf-8")

if __name__ == "__main__":
    main()
