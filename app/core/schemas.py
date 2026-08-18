from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field


class StringEnum(str, Enum):
    pass


class Level(StringEnum):
    LEVEL_I = "Level I"
    LEVEL_II = "Level II"
    LEVEL_III = "Level III"


class Decision(StringEnum):
    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    NOT_APPLICABLE = "not_applicable"


class FeeTier(StringEnum):
    EARLY = "early"
    STANDARD = "standard"
    LATE = "late"
    NOT_APPLICABLE = "not_applicable"


class Candidate(BaseModel):
    candidate_id: str
    name: str
    country: str
    degree_or_experience: bool
    source: str = "ui"


class Attempt(BaseModel):
    candidate_id: str
    level: Level
    exam_date: datetime
    result: str


class RegistrationRequest(BaseModel):
    candidate_id: str
    requested_level: Level
    registration_timestamp: datetime
    waiver_code: str | None = None
    request_id: str | None = None
    exam_window: str = "November 2026"
    source: str = "ui"


class Discount(BaseModel):
    code: str
    amount: Decimal


class DecisionResult(BaseModel):
    decision: Decision
    reason_codes: list[str]
    assumptions_applied: list[str]
    fee_tier: FeeTier
    base_fee: Decimal
    discounts: list[Discount] = Field(default_factory=list)
    final_fee: Decimal


class SignupRequest(BaseModel):
    name: str = Field(min_length=1)
    country: str = Field(min_length=1)
    degree_or_experience: bool


class CandidateLoginRequest(BaseModel):
    candidate_id: str


class LoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str


class RegistrationSubmission(BaseModel):
    requested_level: Level
    waiver_code: str | None = None


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorEnvelope(BaseModel):
    error: ErrorDetail
