from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.db import get_db
from app.models import Application, StatusChange, User
from app.schemas import ApplicationCreate, ApplicationOut, ApplicationUpdate, StatusChangeOut

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("", response_model=ApplicationOut, status_code=201)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    app_row = Application(user_id=user.id, **payload.model_dump())
    db.add(app_row)
    db.flush()                   
    db.add(StatusChange(
        application_id=app_row.id,
        from_status=None,
        to_status=app_row.status,
    ))
    db.commit()
    db.refresh(app_row)
    return app_row


@router.get("", response_model=list[ApplicationOut])
def list_applications(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rows = db.scalars(
        select(Application)
        .where(Application.user_id == user.id)
        .order_by(Application.applied_on.desc())
    ).all()
    return rows


@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    row = db.scalar(
        select(Application).where(
            Application.id == application_id,
            Application.user_id == user.id,
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return row


@router.patch("/{application_id}", response_model=ApplicationOut)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    row = db.scalar(
        select(Application).where(
            Application.id == application_id,
            Application.user_id == user.id,
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Application not found")

    NON_NULLABLE_FIELDS = {"company_name", "role_title", "source", "applied_on", "status"}

    old_status = row.status                                   # ← (1) BEFORE the loop

    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is None and field in NON_NULLABLE_FIELDS:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")
        setattr(row, field, value)

    if "status" in payload.model_fields_set and payload.status is not None:   # ← (2) AFTER the loop
        new_status = payload.status.value
        if new_status != old_status:
            db.add(
                StatusChange(
                    application_id=row.id,
                    from_status=old_status,
                    to_status=new_status,
                )
            )

    db.commit()                                               # ← (3) history commits with the update
    db.refresh(row)
    return row


@router.delete("/{application_id}", status_code=204)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    row = db.scalar(
        select(Application).where(
            Application.id == application_id,
            Application.user_id == user.id,
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(row)
    db.commit()
    return None


@router.get("/{application_id}/timeline", response_model=list[StatusChangeOut])
def application_timeline(
    application_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    row = db.scalar(
        select(Application).where(
            Application.id == application_id,
            Application.user_id == user.id,
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Application not found")

    return db.scalars(
        select(StatusChange)
        .where(StatusChange.application_id == application_id)
        .order_by(StatusChange.changed_at, StatusChange.id)
    ).all()