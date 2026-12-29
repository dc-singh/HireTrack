from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.db import get_db
from app.models import Application, User
from app.schemas.analytics import ApplicationStats, StatusCount

router = APIRouter(prefix="/applications", tags=["analytics"])

STATUS_ORDER = ["applied", "screening", "interview", "offer", "rejected"]
OPEN_STATUSES = ["applied", "screening"]


@router.get("/stats", response_model=ApplicationStats)
def application_stats(idle_days: int = Query(default=14, ge=1, le=365), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(select(Application.status, func.count(Application.id)).where(Application.user_id == user.id).group_by(Application.status)).all()
    
    by_status = {status: 0 for status in STATUS_ORDER}
    
    for status, count in rows:
        by_status[status] = by_status.get(status, 0) + count

    total = sum(by_status.values())
    responded = total - by_status["applied"]
    response_rate = round(responded / total * 100, 1) if total else 0.0

    cutoff = date.today() - timedelta(days=idle_days)
    idle = db.scalar(
        select(func.count(Application.id)).where(
            Application.user_id == user.id,
            Application.status.in_(OPEN_STATUSES),
            Application.applied_on < cutoff,
        )
    )

    return ApplicationStats(
        total=total,
        by_status=by_status,
        response_rate=response_rate,
        idle_over_threshold=idle or 0,
        funnel=[StatusCount(status=s, count=by_status[s]) for s in STATUS_ORDER],
    )