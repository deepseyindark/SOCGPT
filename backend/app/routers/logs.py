import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.dependencies import get_current_user
from app.detection.engine import run_detection
from app.models import LogEvent, LogType, LogUpload, UploadStatus, User
from app.parsers.registry import detect_log_type, get_parser
from app.schemas import LogEventPage, LogUploadOut

router = APIRouter(prefix="/logs", tags=["logs"])

MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB — generous for a demo/portfolio deployment


@router.post("/upload", response_model=LogUploadOut, status_code=201)
async def upload_log(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    log_type: LogType | None = Form(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resolved_type = log_type or detect_log_type(file.filename or "")
    if resolved_type is None:
        raise HTTPException(
            status_code=400,
            detail="Couldn't tell what kind of log this is from the file extension — pick a log type explicitly.",
        )

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="That file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File is larger than the 25 MB demo limit.")

    upload = LogUpload(
        filename=file.filename or "upload",
        log_type=resolved_type,
        status=UploadStatus.pending,
        uploaded_by=current_user.id,
    )
    db.add(upload)
    db.commit()
    db.refresh(upload)

    background_tasks.add_task(process_upload, upload.id, content, resolved_type)

    return upload


def process_upload(upload_id: uuid.UUID, content: bytes, log_type: LogType) -> None:
    """
    Runs after the HTTP response has already been sent. Opens its own DB
    session since the request-scoped one is already closed by then.

    This runs in-process (FastAPI BackgroundTasks) — the right amount of
    complexity for a single-instance demo/portfolio deployment. If this ever
    needs to survive a process restart or scale across multiple backend
    instances, the natural upgrade is a Redis-backed queue (RQ/Celery);
    Redis is already sitting in docker-compose from Phase 1 for exactly
    that kind of upgrade.
    """
    db = SessionLocal()
    try:
        upload = db.query(LogUpload).filter(LogUpload.id == upload_id).first()
        if upload is None:
            return

        upload.status = UploadStatus.processing
        db.commit()

        parser = get_parser(log_type)
        if parser is None:
            raise ValueError(f"No parser registered for log type: {log_type}")

        parsed_events = parser(content)

        new_event_ids: list[uuid.UUID] = []
        for parsed in parsed_events:
            event_id = uuid.uuid4()
            db.add(
                LogEvent(
                    id=event_id,
                    upload_id=upload.id,
                    timestamp=parsed.timestamp,
                    hostname=parsed.hostname,
                    username=parsed.username,
                    source_ip=parsed.source_ip,
                    process_name=parsed.process_name,
                    command_line=parsed.command_line,
                    event_id=parsed.event_id,
                    event_description=parsed.event_description,
                    raw=parsed.raw if isinstance(parsed.raw, str) else json.dumps(parsed.raw),
                )
            )
            new_event_ids.append(event_id)

        upload.status = UploadStatus.completed
        upload.event_count = len(parsed_events)
        upload.processed_at = datetime.now(timezone.utc)
        db.commit()

        # Detection is best-effort and isolated from ingestion: the upload
        # already succeeded by this point, so a rule bug shouldn't flip a
        # good ingestion into a reported failure.
        try:
            run_detection(db, upload.id, new_event_ids)
        except Exception:  # noqa: BLE001
            db.rollback()

    except Exception as exc:  # noqa: BLE001 — background job boundary: record the failure, don't crash silently
        db.rollback()
        upload = db.query(LogUpload).filter(LogUpload.id == upload_id).first()
        if upload:
            upload.status = UploadStatus.failed
            upload.error_message = str(exc)[:500]
            db.commit()
    finally:
        db.close()


@router.get("/uploads", response_model=list[LogUploadOut])
def list_uploads(
    limit: int = Query(default=20, le=100),
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(LogUpload)
        .order_by(LogUpload.uploaded_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("/uploads/{upload_id}", response_model=LogUploadOut)
def get_upload(
    upload_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    upload = db.query(LogUpload).filter(LogUpload.id == upload_id).first()
    if upload is None:
        raise HTTPException(status_code=404, detail="Upload not found")
    return upload


@router.get("/uploads/{upload_id}/events", response_model=LogEventPage)
def get_upload_events(
    upload_id: uuid.UUID,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    upload = db.query(LogUpload).filter(LogUpload.id == upload_id).first()
    if upload is None:
        raise HTTPException(status_code=404, detail="Upload not found")

    base_query = db.query(LogEvent).filter(LogEvent.upload_id == upload_id)
    total = base_query.count()
    items = (
        base_query.order_by(LogEvent.timestamp.asc().nullslast())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return LogEventPage(items=items, total=total, limit=limit, offset=offset)


@router.delete("/uploads/{upload_id}", status_code=204)
def delete_upload(
    upload_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    upload = db.query(LogUpload).filter(LogUpload.id == upload_id).first()
    if upload is None:
        raise HTTPException(status_code=404, detail="Upload not found")
    db.delete(upload)  # cascades to LogEvent rows
    db.commit()
