from fastapi import FastAPI
from app.core.config import settings
from app.routers import health, auth, application, analytics


app = FastAPI(title=settings.app_name, version="0.1.0")

app.include_router(auth.router, prefix=settings.api_v1_prefix)


app.include_router(analytics.router, prefix=settings.api_v1_prefix)
app.include_router(application.router, prefix=settings.api_v1_prefix)
app.include_router(health.router)


@app.get("/")
def root():
    return {"message":f"{settings.app_name} - see /docs for the API"}