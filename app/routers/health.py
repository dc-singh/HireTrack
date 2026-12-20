from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    return {"Status":"OK", "Service":"hiretrack", "Env":"Development"}