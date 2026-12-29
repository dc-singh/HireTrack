from pydantic import BaseModel, Field

class StatusCount(BaseModel):
    status: str
    count: int


class ApplicationStats(BaseModel):
    total: int
    by_status: dict[str, int]
    response_rate: float
    idle_over_threshold: int
    funnel: list[StatusCount]