from datetime import date, datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

PROVIDER_TYPES = ("Hospital", "Clinic", "Mental Health Centre", "Other")
VERIFICATION_STATUSES = ("Verified", "Partially Verified", "Unverified", "Illustrative Demo")
LEAD_STATUSES = (
    "New",
    "Researching",
    "Qualified",
    "Contacted",
    "Interested",
    "Meeting Scheduled",
    "Partnership Discussion",
    "Closed",
    "Not Interested",
)
OUTREACH_CHANNELS = ("Email", "WhatsApp", "LinkedIn")
OUTREACH_STATUSES = ("Draft", "Ready", "Sent (Logged)", "Replied", "Archived")
EXPERIMENT_STATUSES = ("Planned", "Active", "Completed", "Paused")


# -----------------------------------------------------------------------------
# Providers
# -----------------------------------------------------------------------------
class ProviderBase(BaseModel):
    provider_name: str = Field(..., min_length=2, max_length=255)
    provider_type: Literal["Hospital", "Clinic", "Mental Health Centre", "Other"]
    city: str = Field(..., min_length=2, max_length=100)
    locality: Optional[str] = "Unknown"
    specializations: str = Field(..., min_length=2)
    website: Optional[str] = None
    contact_details: Optional[str] = None
    source_url: Optional[str] = None
    verification_status: Literal["Verified", "Partially Verified", "Unverified", "Illustrative Demo"] = "Unverified"
    research_notes: Optional[str] = ""
    is_demo: bool = False

    @field_validator("provider_name", "city", "specializations")
    @classmethod
    def strip_required(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("Field cannot be empty or whitespace")
        return s

    @field_validator("locality", "website", "contact_details", "source_url", "research_notes", mode="before")
    @classmethod
    def strip_optional(cls, v):
        if isinstance(v, str):
            return v.strip()
        return v


class ProviderCreate(ProviderBase):
    pass


class ProviderUpdate(BaseModel):
    provider_name: Optional[str] = Field(None, min_length=2, max_length=255)
    provider_type: Optional[Literal["Hospital", "Clinic", "Mental Health Centre", "Other"]] = None
    city: Optional[str] = Field(None, min_length=2, max_length=100)
    locality: Optional[str] = None
    specializations: Optional[str] = None
    website: Optional[str] = None
    contact_details: Optional[str] = None
    source_url: Optional[str] = None
    verification_status: Optional[Literal["Verified", "Partially Verified", "Unverified", "Illustrative Demo"]] = None
    research_notes: Optional[str] = None
    is_demo: Optional[bool] = None


class ProviderResponse(ProviderBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    lead_count: int = 0
    research_count: int = 0


# -----------------------------------------------------------------------------
# Doctors
# -----------------------------------------------------------------------------
class DoctorBase(BaseModel):
    provider_id: Optional[int] = None
    full_name: str = Field(..., min_length=2, max_length=255)
    role_title: Optional[str] = "Unknown"
    specialty: Optional[str] = "Unknown"
    public_contact: Optional[str] = None
    source_url: Optional[str] = None
    verification_status: Literal["Verified", "Partially Verified", "Unverified", "Illustrative Demo"] = "Unverified"
    notes: Optional[str] = ""
    is_demo: bool = False


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(BaseModel):
    provider_id: Optional[int] = None
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    role_title: Optional[str] = None
    specialty: Optional[str] = None
    public_contact: Optional[str] = None
    source_url: Optional[str] = None
    verification_status: Optional[Literal["Verified", "Partially Verified", "Unverified", "Illustrative Demo"]] = None
    notes: Optional[str] = None


class DoctorResponse(DoctorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


# -----------------------------------------------------------------------------
# Provider Research (Module B)
# -----------------------------------------------------------------------------
class ProviderResearchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_id: int
    provider_name: Optional[str] = None
    research_date: datetime
    model_used: str
    is_ai_generated: bool
    provider_overview: str
    identified_specializations: List[str]
    relevant_departments: List[str]
    brain_health_relevance: str
    partnership_considerations: str
    missing_information: List[str]
    suggested_next_steps: List[str]
    verified_facts: List[str]
    assumptions_and_hypotheses: List[str]
    raw_json: Dict[str, Any]
    disclaimer: str
    is_demo: bool
    created_at: datetime


# -----------------------------------------------------------------------------
# Leads & Rule-based Scoring (Module C)
# -----------------------------------------------------------------------------
class ScoringInputs(BaseModel):
    """
    Transparent rule-based inputs for the experimental business prioritization score (0-100).
    Use 'unknown' whenever information is not verified; unknown values are NEVER penalized as
    negative evidence and are surfaced explicitly under missing_info.
    """
    relevant_specialization: Literal["unknown", "none", "adjacent", "primary"] = "unknown"
    relevant_services: Literal["unknown", "none", "partial", "strong"] = "unknown"
    location_suitability: Literal["unknown", "other_region", "secondary_city", "priority_city"] = "unknown"
    provider_type_scale: Literal["unknown", "solo_or_small", "mid_clinic_or_centre", "hospital_or_multi_dept"] = "unknown"
    verified_contact: Literal["unknown", "none", "general_only", "verified_department_or_dm"] = "unknown"
    relevant_infrastructure: Literal["unknown", "none", "partial", "documented"] = "unknown"


class LeadCreate(BaseModel):
    provider_id: int
    doctor_id: Optional[int] = None
    lead_status: Literal[
        "New",
        "Researching",
        "Qualified",
        "Contacted",
        "Interested",
        "Meeting Scheduled",
        "Partnership Discussion",
        "Closed",
        "Not Interested",
    ] = "New"
    scoring_inputs: Optional[ScoringInputs] = None
    assigned_notes: Optional[str] = ""
    last_contact_date: Optional[date] = None
    next_follow_up_date: Optional[date] = None
    is_demo: bool = False


class LeadUpdate(BaseModel):
    doctor_id: Optional[int] = None
    lead_status: Optional[
        Literal[
            "New",
            "Researching",
            "Qualified",
            "Contacted",
            "Interested",
            "Meeting Scheduled",
            "Partnership Discussion",
            "Closed",
            "Not Interested",
        ]
    ] = None
    scoring_inputs: Optional[ScoringInputs] = None
    assigned_notes: Optional[str] = None
    last_contact_date: Optional[date] = None
    next_follow_up_date: Optional[date] = None


class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_id: int
    provider_name: Optional[str] = None
    provider_city: Optional[str] = None
    provider_type: Optional[str] = None
    provider_specializations: Optional[str] = None
    doctor_id: Optional[int] = None
    doctor_name: Optional[str] = None
    doctor_role: Optional[str] = None
    lead_status: str
    priority_score: float
    priority_category: str
    scoring_inputs: Dict[str, Any]
    score_breakdown: Dict[str, Any]
    missing_info: List[str]
    score_explanation: str
    ai_explanation: Optional[str] = None
    assigned_notes: Optional[str] = ""
    last_contact_date: Optional[date] = None
    next_follow_up_date: Optional[date] = None
    is_demo: bool
    created_at: datetime
    updated_at: datetime


# -----------------------------------------------------------------------------
# Outreach Generator (Module D)
# -----------------------------------------------------------------------------
class OutreachGenerateRequest(BaseModel):
    provider_id: Optional[int] = None
    lead_id: Optional[int] = None
    doctor_id: Optional[int] = None
    recipient_name: str = Field(default="Department Head / Practice Lead", min_length=2, max_length=255)
    provider_name: str = Field(..., min_length=2, max_length=255)
    specialty: str = Field(default="Psychiatry / Neurology", min_length=2, max_length=150)
    channel: Literal["Email", "WhatsApp", "LinkedIn"]
    purpose: str = Field(..., min_length=5, max_length=600)
    verified_context: Optional[str] = ""
    variation_seed: Optional[int] = 0


class OutreachGenerateResponse(BaseModel):
    subject_line: Optional[str] = None
    message_body: str
    model_used: str
    is_ai_generated: bool
    compliance_notes: List[str]
    fallback_reason: Optional[str] = None


class OutreachSaveRequest(BaseModel):
    provider_id: Optional[int] = None
    lead_id: Optional[int] = None
    doctor_id: Optional[int] = None
    recipient_name: str = Field(..., min_length=2, max_length=255)
    provider_name: str = Field(..., min_length=2, max_length=255)
    specialty: str = "Unknown"
    channel: Literal["Email", "WhatsApp", "LinkedIn"]
    purpose: str = Field(..., min_length=2)
    verified_context: Optional[str] = ""
    subject_line: Optional[str] = None
    message_body: str = Field(..., min_length=10)
    status: Literal["Draft", "Ready", "Sent (Logged)", "Replied", "Archived"] = "Draft"
    model_used: str = "manual"
    is_ai_generated: bool = False
    is_demo: bool = False


class OutreachUpdateRequest(BaseModel):
    subject_line: Optional[str] = None
    message_body: Optional[str] = None
    status: Optional[Literal["Draft", "Ready", "Sent (Logged)", "Replied", "Archived"]] = None
    purpose: Optional[str] = None


class OutreachResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_id: Optional[int] = None
    lead_id: Optional[int] = None
    doctor_id: Optional[int] = None
    recipient_name: str
    provider_name: str
    specialty: Optional[str]
    channel: str
    purpose: str
    verified_context: Optional[str]
    subject_line: Optional[str]
    message_body: str
    status: str
    model_used: str
    is_ai_generated: bool
    is_demo: bool
    created_at: datetime
    updated_at: datetime


# -----------------------------------------------------------------------------
# GTM Experiments (Module E)
# -----------------------------------------------------------------------------
class ExperimentResultCreate(BaseModel):
    variant_label: str = Field(..., min_length=1, max_length=100)
    variant_description: str = Field(..., min_length=3)
    messages_sent: int = Field(0, ge=0)
    responses: int = Field(0, ge=0)
    positive_responses: int = Field(0, ge=0)
    meetings_scheduled: int = Field(0, ge=0)
    recorded_date: Optional[date] = None
    notes: Optional[str] = ""
    is_demo: bool = False

    @model_validator(mode="after")
    def validate_counts(self):
        if self.responses > self.messages_sent:
            raise ValueError("Responses cannot exceed messages sent")
        if self.positive_responses > self.responses:
            raise ValueError("Positive responses cannot exceed total responses")
        if self.meetings_scheduled > self.messages_sent:
            raise ValueError("Meetings scheduled cannot exceed messages sent")
        return self


class ExperimentResultUpdate(BaseModel):
    variant_label: Optional[str] = Field(None, min_length=1, max_length=100)
    variant_description: Optional[str] = None
    messages_sent: Optional[int] = Field(None, ge=0)
    responses: Optional[int] = Field(None, ge=0)
    positive_responses: Optional[int] = Field(None, ge=0)
    meetings_scheduled: Optional[int] = Field(None, ge=0)
    recorded_date: Optional[date] = None
    notes: Optional[str] = None


class ExperimentResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    experiment_id: int
    variant_label: str
    variant_description: str
    messages_sent: int
    responses: int
    positive_responses: int
    meetings_scheduled: int
    response_rate: float = 0.0
    positive_response_rate: float = 0.0
    meeting_conversion_rate: float = 0.0
    recorded_date: date
    notes: Optional[str] = ""
    is_demo: bool
    created_at: datetime
    updated_at: datetime


class ExperimentCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    hypothesis: str = Field(..., min_length=5)
    target_audience: str = Field(..., min_length=3, max_length=255)
    channel: str = Field(..., min_length=2, max_length=50)
    status: Literal["Planned", "Active", "Completed", "Paused"] = "Planned"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = ""
    is_demo: bool = False
    variants: Optional[List[ExperimentResultCreate]] = None


class ExperimentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=255)
    hypothesis: Optional[str] = None
    target_audience: Optional[str] = None
    channel: Optional[str] = None
    status: Optional[Literal["Planned", "Active", "Completed", "Paused"]] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None


class ExperimentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    hypothesis: str
    target_audience: str
    channel: str
    status: str
    start_date: Optional[date]
    end_date: Optional[date]
    notes: Optional[str]
    ai_analysis: Optional[Dict[str, Any]] = None
    ai_analysis_date: Optional[datetime] = None
    is_demo: bool
    created_at: datetime
    updated_at: datetime
    results: List[ExperimentResultResponse] = []
    totals: Dict[str, Any] = {}
