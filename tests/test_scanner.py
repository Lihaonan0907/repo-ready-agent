from pathlib import Path
from repo_ready_agent.scanner import CodeScanner

def test_scanner_detects_absolute_path(tmp_path: Path):
    code = tmp_path / "main.py"
    code.write_text("DATA_DIR = '/home/user/dataset'\ndevice = 'cuda:0'\n", encoding="utf-8")
    findings = CodeScanner(tmp_path).scan()
    kinds = {f.kind for f in findings}
    assert "absolute_path" in kinds
    assert "device_setting" in kinds
