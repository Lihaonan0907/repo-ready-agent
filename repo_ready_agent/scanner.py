from __future__ import annotations

import ast
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List

ABS_PATH_PATTERN = re.compile(r"(?P<path>(?:/home|/mnt|/data|/workspace|/Users|[A-Za-z]:\\)[^'\"\s]*)")
DEVICE_PATTERN = re.compile(r"(?P<device>cuda(?::\d+)?|cpu|DEVICE\s*=\s*['\"]?\d+['\"]?)", flags=re.IGNORECASE)
PATH_KEYWORDS = ("data", "dataset", "root", "weight", "weights", "checkpoint", "ckpt", "model", "dir", "path", "output", "save", "log", "texture", "render")

@dataclass
class Finding:
    file: str
    line: int
    kind: str
    value: str
    suggestion: str

class CodeScanner:
    """Scan a repository for release blockers without modifying source code."""

    def __init__(self, project_root: str | Path):
        self.project_root = Path(project_root).resolve()

    def scan(self) -> List[Finding]:
        findings: List[Finding] = []
        for py_file in self.project_root.rglob("*.py"):
            if self._should_skip(py_file):
                continue
            findings.extend(self._scan_text_patterns(py_file))
            findings.extend(self._scan_ast_assignments(py_file))
        return findings

    def _should_skip(self, path: Path) -> bool:
        ignored = {"__pycache__", ".git", ".venv", "venv", "site-packages"}
        return any(part in ignored for part in path.parts)

    def _relative(self, path: Path) -> str:
        try:
            return str(path.relative_to(self.project_root))
        except ValueError:
            return str(path)

    def _scan_text_patterns(self, py_file: Path) -> List[Finding]:
        findings: List[Finding] = []
        lines = py_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        for idx, line in enumerate(lines, start=1):
            for match in ABS_PATH_PATTERN.finditer(line):
                findings.append(Finding(self._relative(py_file), idx, "absolute_path", match.group("path"), "Move this path into configs/default.yaml."))
            if "device" in line.lower() or "cuda" in line.lower() or "DEVICE" in line:
                for match in DEVICE_PATTERN.finditer(line):
                    findings.append(Finding(self._relative(py_file), idx, "device_setting", match.group("device"), "Expose device as a configurable parameter."))
        return findings

    def _scan_ast_assignments(self, py_file: Path) -> List[Finding]:
        findings: List[Finding] = []
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            return findings
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                names = [self._target_name(t) for t in node.targets]
                names = [n for n in names if n]
                value = self._literal_value(node.value)
                if not names or not isinstance(value, str):
                    continue
                if any(k in " ".join(names).lower() for k in PATH_KEYWORDS):
                    if "/" in value or "\\" in value or value.endswith((".pt", ".pth", ".yaml", ".json")):
                        findings.append(Finding(self._relative(py_file), getattr(node, "lineno", 0), "config_candidate", f"{', '.join(names)} = {value}", "Consider moving this variable into configs/default.yaml."))
        return findings

    @staticmethod
    def _target_name(target: ast.AST) -> str:
        if isinstance(target, ast.Name):
            return target.id
        if isinstance(target, ast.Attribute):
            return target.attr
        return ""

    @staticmethod
    def _literal_value(node: ast.AST) -> Any:
        if isinstance(node, ast.Constant):
            return node.value
        return None

def findings_to_dict(findings: List[Finding]) -> List[Dict[str, Any]]:
    return [asdict(f) for f in findings]
