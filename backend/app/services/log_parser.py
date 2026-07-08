import csv
import io
import json
from dataclasses import dataclass

from pydantic import ValidationError

from app.schemas.logs import LogEventInput


@dataclass
class ParseResult:
    total_rows: int
    valid_rows: list[LogEventInput]
    invalid_rows: int


def parse_log_file(content: bytes, file_type: str) -> ParseResult:
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("The file must use UTF-8 encoding") from exc

    raw_rows = _read_csv(text) if file_type == "csv" else _read_json(text)
    valid_rows: list[LogEventInput] = []
    invalid_rows = 0
    for row in raw_rows:
        try:
            valid_rows.append(LogEventInput.model_validate(row))
        except (ValidationError, TypeError):
            invalid_rows += 1
    return ParseResult(
        total_rows=len(raw_rows),
        valid_rows=valid_rows,
        invalid_rows=invalid_rows,
    )


def _read_csv(text: str) -> list[dict[str, object]]:
    try:
        return list(csv.DictReader(io.StringIO(text)))
    except csv.Error as exc:
        raise ValueError("The CSV file could not be parsed") from exc


def _read_json(text: str) -> list[dict[str, object]]:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("The JSON file could not be parsed") from exc
    if isinstance(payload, dict):
        payload = payload.get("events")
    if not isinstance(payload, list) or not all(isinstance(item, dict) for item in payload):
        raise ValueError("JSON must be an array of log objects or an object with an events array")
    return payload
