from __future__ import annotations
import json
import os
import urllib.request
from typing import List
from .scanner import Finding

def summarize_with_llm(findings: List[Finding]) -> str:
    """Optional OpenAI-compatible summary. The tool also works without LLM."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "LLM summary skipped because OPENAI_API_KEY is not set."
    compact = [{"file": f.file, "line": f.line, "kind": f.kind, "value": f.value} for f in findings[:80]]
    payload = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "messages": [
            {"role": "system", "content": "Summarize release blockers and suggest a minimal-intrusion GitHub publication plan."},
            {"role": "user", "content": json.dumps(compact, ensure_ascii=False)}
        ],
        "temperature": 0.2
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except Exception as exc:
        return f"LLM summary failed: {exc}"
