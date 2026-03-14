from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

from src.decisions.models import DecisionStatus, DecisionType


class CriteriaCreate(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=255)]
    description: Annotated[str | None, Field(max_length=1024)] = None
    weight: Annotated[int, Field(ge=1, le=10)]


class CriteriaUpdate(BaseModel):
    name: Annotated[str | None, Field(min_length=1, max_length=255)] = None
    description: Annotated[str | None, Field(max_length=1024)] = None
    weight: Annotated[int | None, Field(ge=1, le=10)] = None


class CriteriaRead(BaseModel):
    id: UUID
    name: str
    description: str | None
    weight: int

    model_config = ConfigDict(from_attributes=True)


class OptionCreate(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=255)]
    description: Annotated[str | None, Field(max_length=1024)] = None
    criteria_list: list[CriteriaCreate] = Field(default_factory=list)


class OptionUpdate(BaseModel):
    name: Annotated[str | None, Field(min_length=1, max_length=255)] = None
    description: Annotated[str | None, Field(max_length=1024)] = None


class OptionRead(BaseModel):
    id: UUID
    name: str
    description: str | None
    criteria_list: list[CriteriaRead] = []

    model_config = ConfigDict(from_attributes=True)



class DecisionCreate(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=255)]
    description: Annotated[str | None, Field(max_length=1024)] = None
    type: DecisionType | None = None
    option_list: list[OptionCreate] = Field(default_factory=list)


class DecisionUpdate(BaseModel):
    name: Annotated[str | None, Field(min_length=1, max_length=255)] = None
    description: Annotated[str | None, Field(max_length=1024)] = None
    type: DecisionType | None = None
    status: DecisionStatus | None = None


class DecisionRead(BaseModel):
    id: UUID
    name: str
    description: str | None
    type: DecisionType | None
    status: DecisionStatus
    option_list: list[OptionRead] = []

    model_config = ConfigDict(from_attributes=True)


class DecisionAiRequest(BaseModel):
    prompt: str | None = None


class DecisionAiResponse(BaseModel):
    text: str
    response_id: str | None = None
    model: str | None = None
