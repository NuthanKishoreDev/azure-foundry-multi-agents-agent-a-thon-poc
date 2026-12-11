"""Strict JSON contracts shared by live and local agents."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Category = Literal['Password Reset', 'VPN Support', 'Outlook Support', 'Hardware Request', 'Software Installation', 'Escalation']
Priority = Literal['Low', 'Medium', 'High', 'Critical']
Sentiment = Literal['Positive', 'Neutral', 'Negative']
Confidence = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, frozen=True)


class Triage(Contract):
    category: Category
    priority: Priority
    sentiment: Sentiment
    confidence: Confidence
    routeTo: Literal['ResolutionAgent']


class Resolution(Contract):
    knowledgeArticleId: str
    title: Text
    resolution: Text
    confidence: Confidence


class Article(Contract):
    id: int
    category: Category
    title: str
    resolution: str
    keywords: str
