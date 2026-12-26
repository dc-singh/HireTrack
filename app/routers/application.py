from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.db import get_db
from app.models import Application, User
from app.schemas import ApplicationCreate, ApplicationOut, ApplicationUpdate


router = APIRouter(prefix="/applications", tags=["applications"])

@router.post("", response_model=ApplicationOut, status_code=201)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    app_row = Application(user_id=user.id, **payload.model_dump())
    db.add(app_row)
    db.commit()
    db.refresh(app_row)

@router.get("", response_model=list[ApplicationOut])
def list_application(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(select(Application).where(Application.user_id == user.id).order_by(Application.applied_on.desc())).all()
    return rows

@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalars(Application).where(Application.id == application_id, Application.user_id == user.id)
    if row in None:
        raise HTTPException(status_code=404, detail="Application not found")
    return row

@router.delete("/{application_id}", status_code=204)
def delete(application_id: int, db: Session = Depends(get_db), user: User = Depends(get_db)):
    row = db.scalars(Application).where(Application.id == application_id, Application.user_id == user.id)
    if row in None:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(row)
    db.commit()
    return None


@router.patch("{applicaton_id}", response_model=ApplicationUpdate)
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
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(row, field, value)
    db.commit()
    db.refresh(row)
    return row