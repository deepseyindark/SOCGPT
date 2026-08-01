from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Alert, AlertStatus, LogEvent, Severity, User
from app.schemas import DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total_events = db.query(func.count(LogEvent.id)).scalar() or 0

    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    logs_today = (
        db.query(func.count(LogEvent.id))
        .filter(LogEvent.created_at >= today_start)
        .scalar()
        or 0
    )

    total_alerts = db.query(func.count(Alert.id)).scalar() or 0

    # Severity cards count only OPEN alerts — a resolved alert shouldn't
    # keep inflating "needs attention" numbers.
    def open_count(severity: Severity) -> int:
        return (
            db.query(func.count(Alert.id))
            .filter(Alert.severity == severity, Alert.status == AlertStatus.open)
            .scalar()
            or 0
        )

    return DashboardSummary(
        total_alerts=total_alerts,
        critical_alerts=open_count(Severity.critical),
        high_alerts=open_count(Severity.high),
        medium_alerts=open_count(Severity.medium),
        low_alerts=open_count(Severity.low),
        total_investigations=0,
        logs_ingested_today=logs_today,
        total_events_ingested=total_events,
    )
