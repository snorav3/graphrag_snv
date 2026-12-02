from enum import Enum

from pydantic import BaseModel


class EntityLabel(Enum):
    LOCATION = "Location"
    DATE = "Date"
    DOG_BREED = "Dog Breed"


class Entity(BaseModel):
    text: str
    label: EntityLabel
    description: str


class Relationship(BaseModel):
    source: str
    target: str
    description: str
    strength: int


class ExtractionResult(BaseModel):
    entities: list[Entity]
    relationships: list[Relationship]


LABELS = ["location", "date", "dog_breed", "property", "skill"]
EMBEDDING_MODEL = "granite-embedding:278m" # "text-embedding-3-small"
EMBEDDING_DIM = 1536
INDEX_NAME = "entity_embeddings"
ENTITY_PROP = 0.4
TOKEN_BUDGET = 50
TOP_K = 10
MAX_CONTEXT_TOKENS_LS = 300


def print_entity():
    print(Entity.model_json_schema())
