import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse
from datetime import datetime

import requests
from crewai.tools import tool

MIRO_API_BASE = "https://api.miro.com/v2"
DEFAULT_DOC_OFFSETS = [(80, 140), (80, 360), (80, 580)]


def _workspace_root() -> Path:
    # src/epd_researcher/tools -> epd_researcher package root
    return Path(__file__).resolve().parents[3]


def _repo_root() -> Path:
    # .../crewai/crew-test/epd-researcher/epd_researcher -> .../crewai
    return _workspace_root().parents[3]


def _resolve_source_path(source_path: str) -> Path:
    source = source_path.strip()
    if not source:
        raise ValueError("Source file path is empty.")

    source_as_path = Path(source)
    if source_as_path.is_absolute() and source_as_path.exists():
        return source_as_path

    workspace_candidate = (_workspace_root() / source).resolve()
    if workspace_candidate.exists():
        return workspace_candidate

    repo_candidate = (_repo_root() / source).resolve()
    if repo_candidate.exists():
        return repo_candidate

    raise FileNotFoundError(f"Source file was not found: {source}")


def _miro_access_token() -> str:
    token = (
        os.getenv("MIRO_ACCESS_TOKEN")
        or os.getenv("MIRO_API_TOKEN")
        or os.getenv("MIRO_API_KEY")
    )
    if not token:
        raise ValueError(
            "Missing Miro token. Set MIRO_ACCESS_TOKEN (or MIRO_API_TOKEN / MIRO_API_KEY) in .env."
        )
    return token


def _headers() -> dict[str, str]:
    return {
        "accept": "application/json",
        "content-type": "application/json",
        "authorization": f"Bearer {_miro_access_token()}",
    }


def _extract_board_id(board_reference: str) -> str:
    if not board_reference:
        raise ValueError("target_board_reference is empty.")

    reference = board_reference.strip()

    if "miro.com/app/board/" in reference:
        board_id = reference.rstrip("/").split("/board/")[-1]
        if board_id:
            return board_id

    parsed = urlparse(reference)
    query = parse_qs(parsed.query)
    board_id_qs = query.get("boardId", [])
    if board_id_qs:
        return board_id_qs[0]

    return reference


def _miro_request(method: str, path: str, params: dict[str, Any] | None = None, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    response = requests.request(
        method=method,
        url=f"{MIRO_API_BASE}{path}",
        headers=_headers(),
        params=params,
        json=payload,
        timeout=30,
    )
    if response.status_code >= 400:
        raise RuntimeError(
            f"Miro API {method} {path} failed ({response.status_code}): {response.text}"
        )
    if response.text:
        return response.json()
    return {}


def _list_frames(board_id: str, frame_title: str) -> list[dict[str, Any]]:
    frames: list[dict[str, Any]] = []
    cursor: str | None = None

    while True:
        params: dict[str, Any] = {"type": "frame", "limit": 50}
        if cursor:
            params["cursor"] = cursor
        payload = _miro_request("GET", f"/boards/{board_id}/items", params=params)
        frames.extend(payload.get("data", []))
        cursor = payload.get("cursor")
        if not cursor:
            break

    exact = [f for f in frames if f.get("data", {}).get("title") == frame_title]
    if exact:
        return exact

    lowered = frame_title.lower()
    return [
        f
        for f in frames
        if f.get("data", {}).get("title", "").strip().lower() == lowered
    ]


def _parse_iso_dt(value: str | None) -> datetime:
    if not value:
        return datetime.min
    parsed = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(parsed)
    except ValueError:
        return datetime.min


def _select_latest_frame(frames: list[dict[str, Any]], frame_title: str, board_id: str) -> dict[str, Any]:
    if not frames:
        raise RuntimeError(f"No frame titled '{frame_title}' found on board {board_id}.")

    # Template-based runs may produce multiple frames with the same title.
    # Always target the most recently created/updated matching frame.
    return sorted(
        frames,
        key=lambda item: (
            _parse_iso_dt(item.get("modifiedAt")),
            _parse_iso_dt(item.get("createdAt")),
        ),
        reverse=True,
    )[0]


def _normalize_source_to_markdown(source_path: str, raw_content: str) -> str:
    suffix = Path(source_path).suffix.lower()
    if suffix == ".json":
        data = json.loads(raw_content)
        if isinstance(data, dict):
            bullets = [f"- **{k}**: {v}" for k, v in data.items()]
            return "\n".join(bullets)
    return raw_content.strip()


def _format_document_body(source_path: str, raw_content: str) -> str:
    normalized = _normalize_source_to_markdown(source_path, raw_content)
    return (
        f"{normalized}\n\n"
        f"## Citations\n"
        f"- Source: `{source_path}`"
    )


def _create_document_item(
    board_id: str,
    frame_id: str,
    title: str,
    content: str,
    x: float,
    y: float,
) -> dict[str, Any]:
    # Create native Miro docs (doc formats), not plain text widgets.
    payload = {
        "data": {
            "contentType": "markdown",
            "content": f"# {title}\n\n{content}",
            "contentVersion": 1,
        },
        "position": {"x": x, "y": y},
        "parent": {"id": frame_id},
    }
    return _miro_request("POST", f"/boards/{board_id}/docs", payload=payload)


def run_resolve_miro_frame_context(board_reference: str, frame_title: str) -> dict[str, Any]:
    board_id = _extract_board_id(board_reference)
    matches = _list_frames(board_id, frame_title)
    target = _select_latest_frame(matches, frame_title, board_id)
    frame_id = target.get("id", "")
    position = target.get("position", {})
    geometry = target.get("geometry", {})
    return {
        "board_id": board_id,
        "frame_id": frame_id,
        "frame_title": target.get("data", {}).get("title", frame_title),
        "frame_x": position.get("x", 0),
        "frame_y": position.get("y", 0),
        "frame_width": geometry.get("width", 0),
        "frame_height": geometry.get("height", 0),
        "candidate_count": len(matches),
        "target_miro_url": f"https://miro.com/app/board/{board_id}/?moveToWidget={frame_id}",
    }


def run_publish_mock_docs_to_miro(
    board_reference: str,
    frame_title: str,
    source_files_csv: str,
) -> dict[str, Any]:
    board_id = _extract_board_id(board_reference)
    frames = _list_frames(board_id, frame_title)
    frame = _select_latest_frame(frames, frame_title, board_id)
    frame_id = frame.get("id", "")
    frame_x = float(frame.get("position", {}).get("x", 0))
    frame_y = float(frame.get("position", {}).get("y", 0))

    source_files = [item.strip() for item in source_files_csv.split(",") if item.strip()]
    if not source_files:
        raise ValueError("source_files_csv is empty.")

    results: list[dict[str, Any]] = []
    for idx, source_path in enumerate(source_files):
        absolute_path = _resolve_source_path(source_path)
        raw_content = absolute_path.read_text(encoding="utf-8")
        title = absolute_path.stem.replace("_", " ").title()
        body = _format_document_body(source_path, raw_content)
        dx, dy = DEFAULT_DOC_OFFSETS[idx % len(DEFAULT_DOC_OFFSETS)]
        created = _create_document_item(
            board_id=board_id,
            frame_id=frame_id,
            title=title,
            content=body,
            x=dx,
            y=dy,
        )
        results.append(
            {
                "source_file": source_path,
                "item_id": created.get("id"),
                "item_type": created.get("type"),
                "x": dx,
                "y": dy,
            }
        )

    return {
        "board_id": board_id,
        "frame_id": frame_id,
        "frame_title": frame.get("data", {}).get("title", frame_title),
        "created_count": len(results),
        "items": results,
        "target_miro_url": f"https://miro.com/app/board/{board_id}/?moveToWidget={frame_id}",
    }


@tool("resolve_miro_frame_context")
def resolve_miro_frame_context(board_reference: str, frame_title: str) -> str:
    """
    Refresh board context and resolve the live frame by title.
    Returns frame metadata including frame id and placement anchors.
    """
    result = run_resolve_miro_frame_context(board_reference, frame_title)
    return json.dumps(result, indent=2)


@tool("publish_mock_docs_to_miro")
def publish_mock_docs_to_miro(
    board_reference: str,
    frame_title: str,
    source_files_csv: str,
) -> str:
    """
    Resolve EPD-Docs frame and publish one board document item per source file.
    """
    report = run_publish_mock_docs_to_miro(
        board_reference=board_reference,
        frame_title=frame_title,
        source_files_csv=source_files_csv,
    )
    return json.dumps(report, indent=2)
