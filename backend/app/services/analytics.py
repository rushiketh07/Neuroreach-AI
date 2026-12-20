"""
NeuroReach AI — Analytics Engine (Pandas + SQLAlchemy)

All dashboard metrics and experiment conversion rates are strictly computed
from actual database records. Nothing is hardcoded.
"""

from collections import Counter
from typing import Any, Dict, List
import pandas as pd
from sqlalchemy.orm import Session

from app.models import (
    Experiment,
    ExperimentResult,
    Lead,
    Outreach,
    Provider,
    ProviderResearch,
)
from app.schemas import LEAD_STATUSES


def compute_rate(numerator: int, denominator: int) -> float:
    if not denominator or denominator <= 0:
        return 0.0
    return round((numerator / denominator) * 100.0, 2)


def enrich_experiment_result(r: ExperimentResult) -> Dict[str, Any]:
    return {
        "id": r.id,
        "experiment_id": r.experiment_id,
        "variant_label": r.variant_label,
        "variant_description": r.variant_description,
        "messages_sent": r.messages_sent,
        "responses": r.responses,
        "positive_responses": r.positive_responses,
        "meetings_scheduled": r.meetings_scheduled,
        "response_rate": compute_rate(r.responses, r.messages_sent),
        "positive_response_rate": compute_rate(r.positive_responses, r.messages_sent),
        "meeting_conversion_rate": compute_rate(r.meetings_scheduled, r.messages_sent),
        "recorded_date": r.recorded_date,
        "notes": r.notes or "",
        "is_demo": bool(r.is_demo),
        "created_at": r.created_at,
        "updated_at": r.updated_at,
    }


def compute_experiment_totals(results: List[ExperimentResult]) -> Dict[str, Any]:
    if not results:
        return {
            "messages_sent": 0,
            "responses": 0,
            "positive_responses": 0,
            "meetings_scheduled": 0,
            "response_rate": 0.0,
            "positive_response_rate": 0.0,
            "meeting_conversion_rate": 0.0,
        }
    df = pd.DataFrame(
        [
            {
                "messages_sent": r.messages_sent,
                "responses": r.responses,
                "positive_responses": r.positive_responses,
                "meetings_scheduled": r.meetings_scheduled,
            }
            for r in results
        ]
    )
    sent = int(df["messages_sent"].sum())
    resp = int(df["responses"].sum())
    pos = int(df["positive_responses"].sum())
    mtg = int(df["meetings_scheduled"].sum())
    return {
        "messages_sent": sent,
        "responses": resp,
        "positive_responses": pos,
        "meetings_scheduled": mtg,
        "response_rate": compute_rate(resp, sent),
        "positive_response_rate": compute_rate(pos, sent),
        "meeting_conversion_rate": compute_rate(mtg, sent),
    }


def compute_dashboard_summary(db: Session) -> Dict[str, Any]:
    providers = db.query(Provider).all()
    leads = db.query(Lead).all()
    outreach_rows = db.query(Outreach).order_by(Outreach.created_at.desc()).all()
    research_rows = db.query(ProviderResearch).order_by(ProviderResearch.research_date.desc()).all()
    exp_results = db.query(ExperimentResult).all()

    total_providers = len(providers)
    has_demo_data = (
        any(p.is_demo for p in providers)
        or any(l.is_demo for l in leads)
        or any(r.is_demo for r in exp_results)
    )

    # Specialty counts using Pandas-backed normalization
    spec_counter: Counter = Counter()
    city_counter: Counter = Counter()
    type_counter: Counter = Counter()
    for p in providers:
        type_counter[p.provider_type] += 1
        city_counter[p.city] += 1
        tokens = [s.strip() for s in (p.specializations or "Unknown").split(",") if s.strip()]
        for t in tokens:
            spec_counter[t] += 1

    providers_by_specialty = [
        {"name": k, "count": v}
        for k, v in spec_counter.most_common(10)
    ]
    providers_by_type = [
        {"name": k, "count": v}
        for k, v in type_counter.most_common()
    ]
    providers_by_city = [
        {"name": k, "count": v}
        for k, v in city_counter.most_common(10)
    ]

    # Lead metrics
    total_leads = len(leads)
    high_priority_leads = sum(1 for l in leads if l.priority_score >= 70)
    contacted_stages = {"Contacted", "Interested", "Meeting Scheduled", "Partnership Discussion", "Closed"}
    leads_contacted = sum(1 for l in leads if l.lead_status in contacted_stages)

    stage_counts = Counter(l.lead_status for l in leads)
    lead_pipeline = [
        {"stage": stage, "count": int(stage_counts.get(stage, 0))}
        for stage in LEAD_STATUSES
    ]

    # Outreach & Experiment metrics (calculated strictly from DB experiment_results)
    total_messages_sent = sum(r.messages_sent for r in exp_results)
    total_responses = sum(r.responses for r in exp_results)
    total_positive_responses = sum(r.positive_responses for r in exp_results)
    total_meetings_scheduled = sum(r.meetings_scheduled for r in exp_results)
    overall_response_rate = compute_rate(total_responses, total_messages_sent)

    # Provider map for display names
    provider_map = {p.id: p.provider_name for p in providers}

    recent_research = [
        {
            "id": r.id,
            "provider_id": r.provider_id,
            "provider_name": provider_map.get(r.provider_id, "Unknown Provider"),
            "research_date": r.research_date.isoformat(),
            "model_used": r.model_used,
            "is_ai_generated": bool(r.is_ai_generated),
            "overview_snippet": (r.provider_overview[:140] + "...") if len(r.provider_overview) > 140 else r.provider_overview,
            "is_demo": bool(r.is_demo),
        }
        for r in research_rows[:6]
    ]

    recent_outreach = [
        {
            "id": o.id,
            "recipient_name": o.recipient_name,
            "provider_name": o.provider_name,
            "channel": o.channel,
            "status": o.status,
            "subject_line": o.subject_line,
            "is_demo": bool(o.is_demo),
            "created_at": o.created_at.isoformat(),
        }
        for o in outreach_rows[:6]
    ]

    return {
        "has_demo_data": has_demo_data,
        "demo_provider_count": sum(1 for p in providers if p.is_demo),
        "metrics": {
            "total_providers": total_providers,
            "total_leads": total_leads,
            "high_priority_leads": high_priority_leads,
            "leads_contacted": leads_contacted,
            "positive_responses": total_positive_responses,
            "meetings_scheduled": total_meetings_scheduled,
            "total_messages_sent": total_messages_sent,
            "total_responses": total_responses,
            "overall_response_rate": overall_response_rate,
            "total_research_reports": len(research_rows),
            "total_outreach_drafts": len(outreach_rows),
        },
        "providers_by_specialty": providers_by_specialty,
        "providers_by_type": providers_by_type,
        "providers_by_city": providers_by_city,
        "lead_pipeline": lead_pipeline,
        "recent_research": recent_research,
        "recent_outreach": recent_outreach,
    }
