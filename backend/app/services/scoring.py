"""
NeuroReach AI — Transparent Rule-Based Lead Scoring Engine (Module C)

Experimental business prioritization framework (0–100 scale).
IMPORTANT:
- This is NOT a clinical suitability assessment.
- Missing information ('unknown') is NOT treated as negative evidence; it is
  scored neutrally as 0 earned / marked "Not Assessed" and surfaced in missing_info.
- Gemini may explain this score, but NEVER determines or alters the numerical value.
"""

from typing import Any, Dict, List, Tuple
from app.schemas import ScoringInputs

CRITERIA_CONFIG: Dict[str, Dict[str, Any]] = {
    "relevant_specialization": {
        "label": "Relevant Medical Specialization",
        "max_points": 30,
        "options": {
            "primary": (30, "Primary brain health specialization (Psychiatry / Neurology / Neuropsychiatry)"),
            "adjacent": (18, "Adjacent specialization (e.g., Neuro-rehab, Psychology, General Medicine with mental health focus)"),
            "none": (0, "No documented relevant specialization"),
            "unknown": (None, "Unknown — not yet verified (not penalized as negative evidence)"),
        },
    },
    "relevant_services": {
        "label": "Relevant Services",
        "max_points": 20,
        "options": {
            "strong": (20, "Documented outpatient/inpatient neuro or mental health services"),
            "partial": (12, "General or partial behavioral/neurology services"),
            "none": (0, "No documented relevant services"),
            "unknown": (None, "Unknown — service catalog not yet verified"),
        },
    },
    "location_suitability": {
        "label": "Location Suitability",
        "max_points": 15,
        "options": {
            "priority_city": (15, "Located in primary pilot research market (Hyderabad metro)"),
            "secondary_city": (10, "Located in secondary target Indian metro city"),
            "other_region": (5, "Outside current initial pilot geography"),
            "unknown": (None, "Unknown — location suitability not assessed"),
        },
    },
    "provider_type_scale": {
        "label": "Provider Type and Scale",
        "max_points": 15,
        "options": {
            "hospital_or_multi_dept": (15, "Hospital or multi-department mental health institution"),
            "mid_clinic_or_centre": (10, "Dedicated Mental Health Centre or multi-doctor specialty clinic"),
            "solo_or_small": (6, "Small or solo clinic / other facility"),
            "unknown": (None, "Unknown — facility type/scale not assessed"),
        },
    },
    "verified_contact": {
        "label": "Verified Professional Contact Information",
        "max_points": 10,
        "options": {
            "verified_department_or_dm": (10, "Publicly verified department or decision-maker contact path"),
            "general_only": (5, "General public institutional reception/contact only"),
            "none": (0, "No public contact information available"),
            "unknown": (None, "Unknown — contact verification pending"),
        },
    },
    "relevant_infrastructure": {
        "label": "Evidence of Relevant Infrastructure",
        "max_points": 10,
        "options": {
            "documented": (10, "Public evidence of diagnostics, outpatient suites, or neuro/rehab infrastructure"),
            "partial": (6, "Limited or indirect indicators of clinical infrastructure"),
            "none": (0, "No relevant infrastructure documented"),
            "unknown": (None, "Unknown — infrastructure details not yet researched"),
        },
    },
}


def infer_scoring_inputs_from_provider(provider) -> ScoringInputs:
    """
    Create conservative initial scoring inputs strictly from documented provider fields.
    Leaves uncertain fields as 'unknown' so missing data is surfaced rather than assumed.
    """
    specs = (provider.specializations or "").lower()
    city = (provider.city or "").lower()
    ptype = provider.provider_type or ""
    contact = (provider.contact_details or "").strip()
    notes = (provider.research_notes or "").lower()

    # Specialization
    if any(k in specs for k in ["psychiatry", "neurology", "neuropsychiatry", "neuromodulation"]):
        rel_spec = "primary"
    elif any(k in specs for k in ["psychology", "rehab", "behavioral", "behavioural", "mental health", "counselling", "counseling"]):
        rel_spec = "adjacent"
    elif specs in ("", "unknown"):
        rel_spec = "unknown"
    else:
        rel_spec = "none"

    # Services (conservative: only mark partial/strong if notes or specializations describe services)
    if any(k in notes for k in ["opd", "inpatient", "outpatient", "rehabilitation", "clinic", "tms", "eeg", "therapy", "counselling"]):
        rel_services = "partial"
    elif any(k in specs for k in ["psychiatry", "neurology"]):
        rel_services = "unknown"
    else:
        rel_services = "unknown"

    # Location suitability
    if "hyderabad" in city:
        loc = "priority_city"
    elif any(c in city for c in ["bengaluru", "bangalore", "mumbai", "delhi", "chennai", "pune", "kolkata", "ahmedabad"]):
        loc = "secondary_city"
    elif city in ("", "unknown"):
        loc = "unknown"
    else:
        loc = "other_region"

    # Provider type / scale
    if ptype == "Hospital":
        scale = "hospital_or_multi_dept"
    elif ptype == "Mental Health Centre":
        scale = "mid_clinic_or_centre"
    elif ptype in ("Clinic", "Other"):
        scale = "solo_or_small"
    else:
        scale = "unknown"

    # Verified contact info
    if not contact or contact.lower() == "unknown" or provider.verification_status == "Illustrative Demo":
        if contact and "illustrative" not in contact.lower():
            verified_contact = "general_only"
        else:
            verified_contact = "unknown"
    elif provider.verification_status == "Verified" and ("dept" in contact.lower() or "department" in contact.lower() or "@" in contact):
        verified_contact = "verified_department_or_dm"
    else:
        verified_contact = "general_only"

    # Infrastructure — never assume without explicit documented notes
    if any(k in notes for k in ["eeg", "mri", "tms", "dedicated unit", "neuro lab", "outpatient wing", "rehab centre", "rehabilitation unit"]):
        infra = "partial"
    else:
        infra = "unknown"

    return ScoringInputs(
        relevant_specialization=rel_spec,
        relevant_services=rel_services,
        location_suitability=loc,
        provider_type_scale=scale,
        verified_contact=verified_contact,
        relevant_infrastructure=infra,
    )


def calculate_lead_score(inputs: ScoringInputs) -> Tuple[float, str, Dict[str, Any], List[str], str]:
    """
    Returns:
      (priority_score, priority_category, score_breakdown, missing_info, explanation)
    """
    total_score = 0.0
    assessed_max = 0
    breakdown: Dict[str, Any] = {}
    missing_info: List[str] = []

    raw = inputs.model_dump()
    for field, cfg in CRITERIA_CONFIG.items():
        selected = raw.get(field, "unknown")
        points, detail = cfg["options"][selected]
        max_pts = cfg["max_points"]
        if points is None:
            breakdown[field] = {
                "label": cfg["label"],
                "selected": selected,
                "points_awarded": 0,
                "max_points": max_pts,
                "assessed": False,
                "note": detail,
            }
            missing_info.append(f"{cfg['label']} ({detail})")
        else:
            total_score += points
            assessed_max += max_pts
            breakdown[field] = {
                "label": cfg["label"],
                "selected": selected,
                "points_awarded": points,
                "max_points": max_pts,
                "assessed": True,
                "note": detail,
            }

    total_score = round(min(100.0, max(0.0, total_score)), 2)

    if total_score >= 70:
        category = "High Priority"
    elif total_score >= 45:
        category = "Medium Priority"
    else:
        category = "Low Priority"

    completeness_pct = round((assessed_max / 100.0) * 100, 1)
    explanation_parts = [
        f"Score: {total_score:.0f}/100 ({category}).",
        f"Data completeness: {assessed_max}/100 points assessed ({completeness_pct:.0f}%).",
    ]
    if missing_info:
        explanation_parts.append(
            f"{len(missing_info)} criterion/criteria remain 'Unknown' and are NOT penalized as negative evidence — "
            "verify these fields before drawing prioritization conclusions."
        )
    else:
        explanation_parts.append("All 6 scoring criteria have been assessed.")
    explanation_parts.append(
        "Note: Experimental business prioritization framework only — NOT a clinical suitability assessment."
    )

    return total_score, category, breakdown, missing_info, " ".join(explanation_parts)
