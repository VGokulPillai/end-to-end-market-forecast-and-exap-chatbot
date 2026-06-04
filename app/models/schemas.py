"""All Pydantic models for the EXAP assessment platform."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# --- Enums ---

class Verdict(str, Enum):
    POSSIBLE = "POSSIBLE"
    NOT_POSSIBLE = "NOT_POSSIBLE"
    CONDITIONAL = "CONDITIONAL"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    NEEDS_LAB_ASSESSMENT = "NEEDS_LAB_ASSESSMENT"


class Intent(str, Enum):
    SIMPLE_QA = "SIMPLE_QA"
    FULL_ASSESSMENT = "FULL_ASSESSMENT"
    EVIDENCE_SEARCH = "EVIDENCE_SEARCH"
    PRODUCT_LOOKUP = "PRODUCT_LOOKUP"
    FOLLOW_UP_RESPONSE = "FOLLOW_UP_RESPONSE"
    REPORT_GENERATION = "REPORT_GENERATION"


class EvidenceConfidence(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class SessionStatus(str, Enum):
    IN_PROGRESS = "IN_PROGRESS"
    AWAITING_INFO = "AWAITING_INFO"
    EVALUATING = "EVALUATING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


# --- Door Parameters ---

class IntumescentSeal(BaseModel):
    type: Optional[str] = None
    width_mm: Optional[float] = None
    depth_mm: Optional[float] = None
    position: Optional[str] = None
    combined_with_smoke_seal: Optional[bool] = None


class GlazingSpec(BaseModel):
    type: Optional[str] = None
    fire_rating_minutes: Optional[int] = None
    max_area_m2: Optional[float] = None
    position: Optional[str] = None
    beading_type: Optional[str] = None


class HardwareSpec(BaseModel):
    hinges: Optional[str] = None
    lock: Optional[str] = None
    closer: Optional[str] = None
    letter_plate: Optional[str] = None
    threshold: Optional[str] = None
    flush_bolt: Optional[str] = None


class FrameSpec(BaseModel):
    material: Optional[str] = None
    depth_mm: Optional[float] = None
    width_mm: Optional[float] = None
    rebate_depth_mm: Optional[float] = None


class DoorBaseline(BaseModel):
    """Tested/certified baseline door configuration."""
    manufacturer: Optional[str] = None
    product_name: Optional[str] = None
    fire_rating_minutes: Optional[int] = None
    height_mm: Optional[float] = None
    width_mm: Optional[float] = None
    thickness_mm: Optional[float] = None
    leaf_count: Optional[int] = Field(None, ge=1, le=2)
    core_material: Optional[str] = None
    facing_material: Optional[str] = None
    lipping: Optional[str] = None
    intumescent_seal: Optional[IntumescentSeal] = None
    glazing: Optional[GlazingSpec] = None
    hardware: Optional[HardwareSpec] = None
    frame: Optional[FrameSpec] = None
    test_evidence_ref: Optional[str] = None


class DoorProposed(BaseModel):
    """Proposed variation from the baseline."""
    height_mm: Optional[float] = None
    width_mm: Optional[float] = None
    thickness_mm: Optional[float] = None
    leaf_count: Optional[int] = Field(None, ge=1, le=2)
    core_material: Optional[str] = None
    facing_material: Optional[str] = None
    lipping: Optional[str] = None
    intumescent_seal: Optional[IntumescentSeal] = None
    glazing: Optional[GlazingSpec] = None
    hardware: Optional[HardwareSpec] = None
    frame: Optional[FrameSpec] = None
    modification_description: Optional[str] = None


# --- Numerical Comparison ---

class DimensionDelta(BaseModel):
    parameter: str
    baseline_value: Optional[float] = None
    proposed_value: Optional[float] = None
    delta: Optional[float] = None
    delta_percent: Optional[float] = None
    unit: str = "mm"
    within_tolerance: Optional[bool] = None
    tolerance_limit: Optional[float] = None


class NumericalComparison(BaseModel):
    deltas: list[DimensionDelta] = Field(default_factory=list)
    area_baseline_m2: Optional[float] = None
    area_proposed_m2: Optional[float] = None
    area_delta_m2: Optional[float] = None
    area_delta_percent: Optional[float] = None
    glazing_area_baseline_m2: Optional[float] = None
    glazing_area_proposed_m2: Optional[float] = None
    glazing_percent_of_leaf: Optional[float] = None


# --- Rules ---

class Rule(BaseModel):
    rule_id: str
    clause_ref: Optional[str] = None
    domain: str = "exap_fire_doors"
    category: str = ""
    parameter: str = ""
    description: str = ""
    logic_type: Optional[str] = None
    threshold_json: Optional[dict[str, Any]] = None
    requires_evidence: bool = False
    source_standard: Optional[str] = None
    notes: Optional[str] = None


class ParameterVerdict(BaseModel):
    parameter: str
    verdict: Verdict
    rule_refs: list[str] = Field(default_factory=list)
    explanation: str = ""
    delta: Optional[DimensionDelta] = None
    conditions: list[str] = Field(default_factory=list)
    evidence_required: bool = False


# --- Evidence ---

class EvidenceItem(BaseModel):
    evidence_id: Optional[str] = None
    source: str = ""
    title: str = ""
    url: Optional[str] = None
    snippet: str = ""
    confidence: EvidenceConfidence = EvidenceConfidence.MEDIUM
    relevance_score: Optional[float] = None
    manufacturer: Optional[str] = None
    document_type: Optional[str] = None


# --- Follow-up Questions ---

class FollowUpQuestion(BaseModel):
    question: str
    parameter_target: str
    reason: str = ""
    options: list[str] = Field(default_factory=list)


# --- Assessment Result ---

class AssessmentResult(BaseModel):
    session_id: str
    baseline: Optional[DoorBaseline] = None
    proposed: Optional[DoorProposed] = None
    comparison: Optional[NumericalComparison] = None
    verdicts: list[ParameterVerdict] = Field(default_factory=list)
    overall_verdict: Optional[Verdict] = None
    evidence: list[EvidenceItem] = Field(default_factory=list)
    follow_ups: list[FollowUpQuestion] = Field(default_factory=list)
    missing_parameters: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    disclaimer: str = ""


# --- Report ---

class ReportResult(BaseModel):
    report_id: str
    session_id: str
    title: str = ""
    markdown_content: str = ""
    pdf_path: Optional[str] = None
    generated_at: Optional[datetime] = None


# --- Session ---

class SessionState(BaseModel):
    session_id: str
    status: SessionStatus = SessionStatus.IN_PROGRESS
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    baseline: Optional[DoorBaseline] = None
    proposed: Optional[DoorProposed] = None
    comparison: Optional[NumericalComparison] = None
    verdicts: list[ParameterVerdict] = Field(default_factory=list)
    overall_verdict: Optional[Verdict] = None
    evidence: list[EvidenceItem] = Field(default_factory=list)
    follow_ups: list[FollowUpQuestion] = Field(default_factory=list)
    missing_parameters: list[str] = Field(default_factory=list)
    conversation_history: list[dict[str, str]] = Field(default_factory=list)


# --- API Request/Response Models ---

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    domain: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    response: str
    intent: Optional[Intent] = None
    follow_ups: list[FollowUpQuestion] = Field(default_factory=list)
    assessment_snapshot: Optional[AssessmentResult] = None


class ExtractRequest(BaseModel):
    session_id: str
    text: str


class ExtractResponse(BaseModel):
    session_id: str
    baseline: Optional[DoorBaseline] = None
    proposed: Optional[DoorProposed] = None
    missing_parameters: list[str] = Field(default_factory=list)
    follow_ups: list[FollowUpQuestion] = Field(default_factory=list)


class CompareRequest(BaseModel):
    session_id: str


class CompareResponse(BaseModel):
    session_id: str
    comparison: NumericalComparison


class EvaluateRequest(BaseModel):
    session_id: str


class EvaluateResponse(BaseModel):
    session_id: str
    verdicts: list[ParameterVerdict] = Field(default_factory=list)
    overall_verdict: Optional[Verdict] = None
    evidence_gaps: list[str] = Field(default_factory=list)


class EvidenceSearchRequest(BaseModel):
    session_id: str
    query: Optional[str] = None
    manufacturer: Optional[str] = None
    product: Optional[str] = None


class EvidenceSearchResponse(BaseModel):
    results: list[EvidenceItem] = Field(default_factory=list)


class ReportRequest(BaseModel):
    session_id: str
    include_pdf: bool = True


class ReportResponse(BaseModel):
    report: ReportResult


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "2.0.0"
    features: dict[str, bool] = Field(default_factory=dict)
