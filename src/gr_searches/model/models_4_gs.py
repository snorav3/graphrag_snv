from pydantic import BaseModel, Field


class Cluster(BaseModel):
    node: str
    cluster: int
    level: int
    parent_cluster: int | None
    is_final_cluster: bool


class Finding(BaseModel):
    summary: str
    explanation: str


class CommunityReport(BaseModel):
    title: str
    summary: str
    rating: float = Field(ge=0, le=10)
    rating_explanation: str
    key_entities: list[str]
    findings: list[Finding]


class Point(BaseModel):
    description: str
    score: int = Field(ge=0, le=100)


class MapResponse(BaseModel):
    points: list[Point]


MAP_BATCH_TOKENS = 8000
CONCURRENT_BATCHES = 32
REDUCE_BUDGET_TOKENS = 8000
RESOLUTION = 1.0
SEED = 42
MAX_CLUSTER_SIZE = 6
MAX_CONTEXT_TOKENS_GS = 4000
