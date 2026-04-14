# EPD Researcher (CrewAI + Miro)

Public demo project that uses CrewAI to transform mocked EPD data and publish one native Miro doc per source file into the `EPD-Docs` frame.

## Overview

On each `run_crew` execution, the flow:

- Reads mocked source files from `epd_researcher/knowledge/`
- Resolves the live `EPD-Docs` frame on the target board (frame ID can change per run)
- Creates exactly 3 Miro doc-format items (one per source file)
- Writes a publish report to `epd_researcher/publish_execution_result.json`

## Project Structure

- `epd_researcher/src/epd_researcher/config/agents.yaml`
- `epd_researcher/src/epd_researcher/config/tasks.yaml`
- `epd_researcher/src/epd_researcher/crew.py`
- `epd_researcher/src/epd_researcher/main.py`
- `epd_researcher/src/epd_researcher/tools/miro_publish_tools.py`

## Requirements

- Python `>=3.10,<3.14`
- Network access to Gemini + Miro APIs
- Miro token with `boards:write` scope

## Setup

```bash
cd epd_researcher
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install "crewai[google-genai]==1.14.1"
cp .env.example .env
```

Then update `.env` with real credentials.

## Environment Variables

Use `epd_researcher/.env.example` as a template:

- `MODEL` (example: `gemini/gemini-2.0-flash`)
- `GEMINI_API_KEY`
- `MIRO_ACCESS_TOKEN`

## Security Notes (Public Repo)

- Never commit real credentials.
- `.env` is git-ignored and should remain local only.
- Keep all shared examples in `.env.example` with placeholders.

## Run

```bash
cd epd_researcher
source .venv/bin/activate
run_crew
```

## Verify Output

After a run, check:

- `epd_researcher/publish_execution_result.json`
  - `frame_id` (live resolved)
  - `created_count` (expected `3`)
  - `items[].item_type` (expected `doc_format`)
- `target_miro_url` to open the exact frame where docs were created