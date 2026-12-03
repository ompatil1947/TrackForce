# Coding Task Factory (TrackForce)

Part 1 of the Coding Task Factory: sample repositories, AST code inspector, resilient LLM client, feature-task generator, and Flask web UI (skeleton + Tasks browser).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"
```

## Run All Project Tests (One Command)

```bash
for p in shop_app todo_cli config_parser; do (cd "projects/$p" && pytest -v) || exit 1; done
```

## Run Modules Standalone

- **AST Inspector**:
  ```bash
  python inspector.py projects/shop_app
  ```
- **LLM Client Check**:
  ```bash
  python llm_client.py --check-config
  ```
- **Task Generator**:
  ```bash
  python generator.py --repo shop_app --difficulty easy --seed 1 --task-id task_001
  ```

## Run the Website

```bash
python -m web.app
# or: flask --app web.app run
```

Open http://127.0.0.1:5000 (or `/tasks`).
