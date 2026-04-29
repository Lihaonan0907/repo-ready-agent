from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List
import yaml
from .scanner import Finding, findings_to_dict

def generate_default_config(findings: List[Finding]) -> Dict:
    return {
        "runtime": {"device": "cuda:0", "seed": 0},
        "paths": {
            "dataset_path": "data/your_dataset",
            "yolo_weights": "checkpoints/yolov5.pt",
            "object3d_data_dir": "assets/object3d",
            "texture_init_path": "assets/texture_init.pt",
            "output_dir": "outputs"
        },
        "training": {"batch_size": 1, "epochs": 1, "num_workers": 0},
        "diffusion": {"step_t": 50},
        "loss_weights": {"adversarial": 1.0, "total_variation": 0.1, "nps": 0.01},
        "renderer": {"pitch": 0.0, "yaw": 0.0, "distance": 1.0},
        "detected_release_blockers": {
            "num_findings": len(findings),
            "num_absolute_paths": sum(f.kind == "absolute_path" for f in findings),
            "num_device_settings": sum(f.kind == "device_setting" for f in findings)
        }
    }

def generate_report(project_root: Path, findings: List[Finding]) -> str:
    counter = Counter(f.kind for f in findings)
    by_file = defaultdict(list)
    for item in findings:
        by_file[item.file].append(item)
    lines = [
        "# RepoReady-Agent Release Report", "",
        f"Project root: `{project_root}`", "",
        "## Summary", "",
        f"- Total findings: **{len(findings)}**",
        f"- Absolute paths: **{counter.get('absolute_path', 0)}**",
        f"- Device settings: **{counter.get('device_setting', 0)}**",
        f"- Config candidates: **{counter.get('config_candidate', 0)}**", "",
        "## Recommended Plan", "",
        "1. Keep original algorithm code unchanged.",
        "2. Move paths and device settings into `configs/default.yaml`.",
        "3. Add `tools/check_paths.py` before training.",
        "4. Add `scripts/run_train.sh` as a reproducible entry point.",
        "5. Update README with installation and data preparation instructions.", "",
        "## Findings by File", ""
    ]
    for file, items in sorted(by_file.items()):
        lines.append(f"### `{file}`")
        lines.append("")
        for item in items:
            lines.append(f"- Line {item.line}: **{item.kind}** `{item.value}`  \n  Suggestion: {item.suggestion}")
        lines.append("")
    if not findings:
        lines.append("No release blockers were detected.")
    return "\n".join(lines)

def generate_gitignore() -> str:
    return """__pycache__/
*.py[cod]
*.egg-info/
.pytest_cache/
.venv/
venv/
data/*
!data/README.md
checkpoints/*
!checkpoints/README.md
outputs/*
!outputs/README.md
runs/
logs/
*.pt
*.pth
*.onnx
*.obj
*.fbx
*.blend
.DS_Store
"""

def generate_run_train() -> str:
    return """#!/usr/bin/env bash
set -e
CONFIG=${1:-configs/default.yaml}
python Pytorch3D/yolov5/main_gen.py --config "${CONFIG}"
"""

def generate_check_paths() -> str:
    return """#!/usr/bin/env python3
import argparse
from pathlib import Path
import yaml

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', default='configs/default.yaml')
    args = parser.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text(encoding='utf-8'))
    ok = True
    for name, value in cfg.get('paths', {}).items():
        path = Path(str(value))
        exists = path.exists()
        print(f'{name:24s} {str(path):60s} {\"OK\" if exists else \"MISSING\"}')
        if name != 'output_dir' and not exists:
            ok = False
    if not ok:
        raise SystemExit('Some required paths are missing. Please update configs/default.yaml.')

if __name__ == '__main__':
    main()
"""

def write_outputs(project_root: Path, out_dir: Path, findings: List[Finding]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "findings.json").write_text(json.dumps(findings_to_dict(findings), ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "report.md").write_text(generate_report(project_root, findings), encoding="utf-8")
    (out_dir / "default.yaml").write_text(yaml.safe_dump(generate_default_config(findings), allow_unicode=True, sort_keys=False), encoding="utf-8")
    (out_dir / "gitignore_template.txt").write_text(generate_gitignore(), encoding="utf-8")
    (out_dir / "run_train.sh").write_text(generate_run_train(), encoding="utf-8")
    (out_dir / "check_paths.py").write_text(generate_check_paths(), encoding="utf-8")
