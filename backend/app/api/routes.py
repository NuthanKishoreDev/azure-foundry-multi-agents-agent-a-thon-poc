import sqlite3
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from app.telemetry import event

router = APIRouter()


class Email(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    email: str = Field(min_length=1, max_length=12000)


class Decision(BaseModel):
    decision: Literal['approved', 'escalated']


class Recommendation(BaseModel):
    id: str
    category: str
    priority: str
    sentiment: str
    triageConfidence: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    article: str
    knowledgeArticleId: str
    resolution: str
    mode: Literal['offline', 'foundry']


def service(request: Request):
    return request.app.state.orchestrator


@router.get('/health')
def health(request: Request):
    try:
        request.app.state.store.health()
    except sqlite3.Error:
        raise HTTPException(503, 'Knowledge store unavailable') from None
    return {'status': 'ok', 'mode': request.app.state.settings.agent_mode}


@router.post('/api/process-email', response_model=Recommendation)
def process(body: Email, orchestrator=Depends(service)):
    try:
        return orchestrator.process(body.email)
    except sqlite3.Error:
        raise HTTPException(503, 'Knowledge store unavailable') from None
    except (RuntimeError, ValueError) as exc:
        event('workflow.error', error_type=type(exc).__name__)
        raise HTTPException(502, 'Agent could not produce a valid recommendation. Retry or review manually.') from None


@router.post('/api/cases/{case_id}/decision', response_model=Decision)
def decide(case_id: UUID, body: Decision, request: Request):
    try:
        request.app.state.store.decide(str(case_id), body.decision)
    except KeyError:
        raise HTTPException(404, 'Case not found') from None
    except ValueError:
        raise HTTPException(409, 'Case already has a different decision') from None
    except sqlite3.Error:
        raise HTTPException(503, 'Case store unavailable') from None
    return body
