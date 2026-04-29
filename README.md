# RepoReady-Agent

RepoReady-Agent is a lightweight AI-assisted engineering agent for preparing legacy research code for GitHub release without changing the original algorithmic logic.

It scans a local Python project, finds hard-coded paths and device settings, and generates a release report plus GitHub helper files such as `configs/default.yaml`, `.gitignore`, `scripts/run_train.sh`, and `tools/check_paths.py`.

## Core Idea

Many research repositories can only run on the author's machine because dataset paths, checkpoint paths, CUDA device IDs, and renderer/model paths are hard-coded. RepoReady-Agent keeps the original code unchanged and helps the author make the repository reproducible.

## Features

- Detect absolute paths such as `/home/user/...`
- Detect device settings such as `cuda:0` and `DEVICE='0'`
- Detect likely dataset, checkpoint, output, and model-path variables
- Generate a Markdown release report
- Generate a default YAML config template
- Generate `.gitignore`, `run_train.sh`, and `check_paths.py`
- Optional LLM summary through an OpenAI-compatible API key

## Installation

```bash
pip install -e .
```

## Usage

```bash
repo-ready-agent scan /path/to/project --out release_report
repo-ready-agent init /path/to/project --out release_report
```

## Design Rule

The agent follows a minimal-intrusion policy:

1. Do not rewrite algorithm code.
2. Do not change model architecture.
3. Do not change loss functions.
4. Do not change training loops.
5. Only generate reports and helper files.
