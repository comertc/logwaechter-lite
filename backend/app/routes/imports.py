import json
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from sqlalchemy import select

from app.config.settings import get_settings
from app.detection import run_detection
from app.models.log_event import LogEvent
from app.models.log_import import LogImport
from app.routes.dependencies import CurrentUser, Database
from app.schemas.logs import ImportResponse, LogEventInput
from app.services.demo_data import build_demo_events
from app.services.log_parser import parse_log_file

router = APIRouter(prefix="/api/imports", tags=["imports"])


@router.post("/upload", response_model=ImportResponse, status_code=status.HTTP_201_CREATED)
async def upload_logs(
    current_user: CurrentUser,
    db: Database,
    file: Annotated[UploadFile, File()],
) -> ImportResponse:
    suffix = Path(file.filename or "").suffix.lower().lstrip(".")
    if suffix not in {"csv", "json"}:
        raise HTTPException(status_code=415, detail="Only CSV and JSON files are supported")
    content = await file.read(get_settings().max_upload_bytes + 1)
    if len(content) > get_settings().max_upload_bytes:
        raise HTTPException(status_code=413, detail="File exceeds the 5 MB upload limit")
    try:
        parsed = parse_log_file(content, suffix)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if not parsed.valid_rows:
        raise HTTPException(status_code=422, detail="The file contains no valid log rows")
    return _save_import(
        db,
        current_user.id,
        file.filename or f"upload.{suffix}",
        suffix,
        parsed.valid_rows,
        parsed.total_rows,
        parsed.invalid_rows,
    )


@router.post("/demo", response_model=ImportResponse, status_code=status.HTTP_201_CREATED)
def load_demo(current_user: CurrentUser, db: Database) -> ImportResponse:
    events = build_demo_events()
    return _save_import(db, current_user.id, "demo-events.json", "json", events, len(events), 0)


@router.get("", response_model=list[ImportResponse])
def list_imports(current_user: CurrentUser, db: Database) -> list[LogImport]:
    return list(
        db.scalars(
            select(LogImport)
            .where(LogImport.user_id == current_user.id)
            .order_by(LogImport.imported_at.desc())
        )
    )


@router.get("/{import_id}", response_model=ImportResponse)
def get_import(import_id: int, current_user: CurrentUser, db: Database) -> LogImport:
    log_import = db.scalar(
        select(LogImport).where(
            LogImport.id == import_id,
            LogImport.user_id == current_user.id,
        )
    )
    if log_import is None:
        raise HTTPException(status_code=404, detail="Import not found")
    return log_import


def _save_import(
    db: Database,
    user_id: int,
    filename: str,
    file_type: str,
    rows: list[LogEventInput],
    total_rows: int,
    invalid_rows: int,
) -> ImportResponse:
    log_import = LogImport(
        user_id=user_id,
        filename=filename,
        file_type=file_type,
        total_rows=total_rows,
        valid_rows=len(rows),
        invalid_rows=invalid_rows,
    )
    db.add(log_import)
    db.flush()
    events = [
        LogEvent(
            user_id=user_id,
            import_id=log_import.id,
            **row.model_dump(),
            raw_message=json.dumps(row.model_dump(mode="json")),
        )
        for row in rows
    ]
    db.add_all(events)
    db.flush()
    alerts = run_detection(db, user_id, events)
    db.commit()
    db.refresh(log_import)
    return ImportResponse.model_validate(log_import).model_copy(
        update={"alerts_created": len(alerts)}
    )
