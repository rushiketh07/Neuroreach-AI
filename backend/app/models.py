from datetime import datetime, date, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Provider(Base):
    __tablename__ = "providers"

    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(255), nullable=False, index=True)
    provider_type = Column(String(50), nullable=False, index=True)  # Hospital, Clinic, Mental Health Centre, Other
    city = Column(String(100), nullable=False, index=True)
    locality = Column(String(150), default="Unknown")
    specializations = Column(Text, nullable=False, default="Unknown")
    website = Column(String(500), nullable=True)
    contact_details = Column(Text, nullable=True)
    source_url = Column(String(500), nullable=True)
    verification_status = Column(String(50), nullable=False, default="Unverified")
    research_notes = Column(Text, default="")
    is_demo = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    doctors = relationship("Doctor", back_populates="provider")
    research_reports = relationship("ProviderResearch", back_populates="provider", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="provider", cascade="all, delete-orphan")
    outreach_messages = relationship("Outreach", back_populates="provider")


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id", ondelete="SET NULL"), nullable=True, index=True)
    full_name = Column(String(255), nullable=False)
    role_title = Column(String(150), default="Unknown")
    specialty = Column(String(150), default="Unknown")
    public_contact = Column(Text, nullable=True)
    source_url = Column(String(500), nullable=True)
    verification_status = Column(String(50), nullable=False, default="Unverified")
    notes = Column(Text, default="")
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    provider = relationship("Provider", back_populates="doctors")
    leads = relationship("Lead", back_populates="doctor")
    outreach_messages = relationship("Outreach", back_populates="doctor")


class ProviderResearch(Base):
    __tablename__ = "provider_research"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id", ondelete="CASCADE"), nullable=False, index=True)
    research_date = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    model_used = Column(String(100), nullable=False, default="fallback-deterministic")
    is_ai_generated = Column(Boolean, nullable=False, default=False)
    provider_overview = Column(Text, nullable=False)
    identified_specializations = Column(JSON, nullable=False, default=list)
    relevant_departments = Column(JSON, nullable=False, default=list)
    brain_health_relevance = Column(Text, nullable=False)
    partnership_considerations = Column(Text, nullable=False)
    missing_information = Column(JSON, nullable=False, default=list)
    suggested_next_steps = Column(JSON, nullable=False, default=list)
    verified_facts = Column(JSON, nullable=False, default=list)
    assumptions_and_hypotheses = Column(JSON, nullable=False, default=list)
    raw_json = Column(JSON, nullable=False, default=dict)
    disclaimer = Column(
        Text,
        nullable=False,
        default="Experimental research summary based strictly on supplied record fields. Not a clinical recommendation or EASE suitability determination.",
    )
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    provider = relationship("Provider", back_populates="research_reports")


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id", ondelete="SET NULL"), nullable=True)
    lead_status = Column(String(50), nullable=False, default="New", index=True)
    priority_score = Column(Float, nullable=False, default=0.0, index=True)
    priority_category = Column(String(30), nullable=False, default="Low Priority")
    scoring_inputs = Column(JSON, nullable=False, default=dict)
    score_breakdown = Column(JSON, nullable=False, default=dict)
    missing_info = Column(JSON, nullable=False, default=list)
    score_explanation = Column(Text, nullable=False, default="")
    ai_explanation = Column(Text, nullable=True)
    assigned_notes = Column(Text, default="")
    last_contact_date = Column(Date, nullable=True)
    next_follow_up_date = Column(Date, nullable=True)
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    provider = relationship("Provider", back_populates="leads")
    doctor = relationship("Doctor", back_populates="leads")
    outreach_messages = relationship("Outreach", back_populates="lead")


class Outreach(Base):
    __tablename__ = "outreach"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id", ondelete="SET NULL"), nullable=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="SET NULL"), nullable=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id", ondelete="SET NULL"), nullable=True)
    recipient_name = Column(String(255), nullable=False, default="Unknown")
    provider_name = Column(String(255), nullable=False)
    specialty = Column(String(150), default="Unknown")
    channel = Column(String(30), nullable=False, index=True)  # Email, WhatsApp, LinkedIn
    purpose = Column(Text, nullable=False)
    verified_context = Column(Text, default="")
    subject_line = Column(String(255), nullable=True)
    message_body = Column(Text, nullable=False)
    status = Column(String(40), nullable=False, default="Draft")
    model_used = Column(String(100), nullable=False, default="fallback-template")
    is_ai_generated = Column(Boolean, nullable=False, default=False)
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    provider = relationship("Provider", back_populates="outreach_messages")
    lead = relationship("Lead", back_populates="outreach_messages")
    doctor = relationship("Doctor", back_populates="outreach_messages")


class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    hypothesis = Column(Text, nullable=False)
    target_audience = Column(String(255), nullable=False)
    channel = Column(String(50), nullable=False)
    status = Column(String(40), nullable=False, default="Planned")
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    notes = Column(Text, default="")
    ai_analysis = Column(JSON, nullable=True)
    ai_analysis_date = Column(DateTime(timezone=True), nullable=True)
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    results = relationship("ExperimentResult", back_populates="experiment", cascade="all, delete-orphan")


class ExperimentResult(Base):
    __tablename__ = "experiment_results"

    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(Integer, ForeignKey("experiments.id", ondelete="CASCADE"), nullable=False, index=True)
    variant_label = Column(String(100), nullable=False)
    variant_description = Column(Text, nullable=False)
    messages_sent = Column(Integer, nullable=False, default=0)
    responses = Column(Integer, nullable=False, default=0)
    positive_responses = Column(Integer, nullable=False, default=0)
    meetings_scheduled = Column(Integer, nullable=False, default=0)
    recorded_date = Column(Date, nullable=False, default=date.today)
    notes = Column(Text, default="")
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    experiment = relationship("Experiment", back_populates="results")
