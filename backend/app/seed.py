"""
NeuroReach AI — Clearly Labelled Illustrative Demo Dataset Seeder

IMPORTANT:
- Contains 20 ILLUSTRATIVE / SYNTHETIC provider records so the MVP works out of the box.
- Does NOT invent real hospital names, doctor identities, contact details, or commercial facts.
- Every demo record has is_demo=True and verification_status='Illustrative Demo' (for providers).
- For real verified Hyderabad institutions with public source URLs, see research/provider_database.csv.
"""

from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.models import (
    Doctor,
    Experiment,
    ExperimentResult,
    Lead,
    Outreach,
    Provider,
    ProviderResearch,
)
from app.schemas import ScoringInputs
from app.services.scoring import calculate_lead_score
from app.services.gemini_service import analyze_provider

DEMO_PROVIDERS = [
    ("Demo Provider 01 — Multispecialty Hospital", "Hospital", "Hyderabad", "Central Corridor (Illustrative)", "Psychiatry, Neurology, Internal Medicine", "Illustrative outpatient & inpatient departments for demo filtering."),
    ("Demo Provider 02 — Mental Health Centre", "Mental Health Centre", "Hyderabad", "West IT Corridor (Illustrative)", "Psychiatry, Clinical Psychology", "Illustrative specialty mental health centre record; contact not real."),
    ("Demo Provider 03 — Neurology Clinic", "Clinic", "Hyderabad", "South Zone (Illustrative)", "Neurology, Neuro-rehabilitation", "Illustrative mid-sized outpatient neurology clinic for scoring tests."),
    ("Demo Provider 04 — Multispecialty Hospital", "Hospital", "Hyderabad", "East Metro Zone (Illustrative)", "Neurology, Neurosurgery, Psychiatry", "Illustrative large hospital with multi-department placeholder notes (EEG / OPD)."),
    ("Demo Provider 05 — Mind & Wellness Clinic", "Clinic", "Hyderabad", "North Zone (Illustrative)", "Psychiatry, Counselling", "Illustrative community outpatient psychiatry clinic."),
    ("Demo Provider 06 — Neuro Care Centre", "Mental Health Centre", "Hyderabad", "Banjara Area (Illustrative)", "Neuropsychiatry, Psychiatry, Psychology", "Illustrative dedicated neuropsychiatry outpatient unit for demo workflow."),
    ("Demo Provider 07 — Rehabilitation Facility", "Other", "Hyderabad", "Secunderabad Zone (Illustrative)", "Neuro-rehabilitation, Physiotherapy, Occupational Therapy", "Illustrative post-acute rehabilitation facility; department scope unverified."),
    ("Demo Provider 08 — Community Hospital", "Hospital", "Hyderabad", "Central Metro (Illustrative)", "General Medicine, Psychiatry", "Illustrative general hospital with limited specialty notes supplied."),
    ("Demo Provider 09 — Behavioral Health Clinic", "Clinic", "Hyderabad", "Jubilee Area (Illustrative)", "Clinical Psychology, Behavioral Therapy", "Illustrative behavioral therapy clinic without documented neurology wing."),
    ("Demo Provider 10 — Tertiary Care Hospital", "Hospital", "Hyderabad", "West Corridor (Illustrative)", "Neurology, Psychiatry, Sleep Medicine", "Illustrative tertiary hospital placeholder with outpatient wing notes."),
    ("Demo Provider 11 — Regional Mental Health Institute", "Mental Health Centre", "Bengaluru", "Central Zone (Illustrative)", "Psychiatry, Neuropsychiatry, Addiction Medicine", "Illustrative secondary-city mental health institute for geographic filter demo."),
    ("Demo Provider 12 — Specialty Neurology Hospital", "Hospital", "Bengaluru", "South Corridor (Illustrative)", "Neurology, Neuro-rehabilitation", "Illustrative secondary-city neurology hospital."),
    ("Demo Provider 13 — Urban Psychiatry Clinic", "Clinic", "Mumbai", "Suburban West (Illustrative)", "Psychiatry, Psychotherapy", "Illustrative Mumbai clinic record for multi-city chart demo."),
    ("Demo Provider 14 — Brain & Spine Hospital", "Hospital", "Mumbai", "Central District (Illustrative)", "Neurology, Neurosurgery", "Illustrative hospital placeholder with EEG/MRI diagnostic notes."),
    ("Demo Provider 15 — De-addiction & Mental Health Centre", "Mental Health Centre", "Delhi", "South District (Illustrative)", "Psychiatry, Addiction Medicine, Counselling", "Illustrative Delhi centre for demo distribution."),
    ("Demo Provider 16 — Outpatient Neuro Clinic", "Clinic", "Chennai", "East District (Illustrative)", "Neurology, Geriatric Care", "Illustrative Chennai clinic record."),
    ("Demo Provider 17 — Multispecialty Teaching Hospital", "Hospital", "Pune", "West District (Illustrative)", "Psychiatry, Neurology, Clinical Psychology", "Illustrative academic-style hospital placeholder."),
    ("Demo Provider 18 — Psychological Wellness Centre", "Mental Health Centre", "Kolkata", "Central District (Illustrative)", "Clinical Psychology, Counselling", "Illustrative wellness centre without psychiatry confirmation."),
    ("Demo Provider 19 — General Clinic Placeholder", "Clinic", "Hyderabad", "Outer Ring Zone (Illustrative)", "General Medicine", "Illustrative low-overlap clinic to demonstrate scoring differences."),
    ("Demo Provider 20 — Unknown Specialty Facility", "Other", "Hyderabad", "Unknown", "Unknown", "Illustrative incomplete record to test missing-information handling (not penalized as negative)."),
]

DEMO_DOCTORS = [
    (0, "Illustrative Contact A (Dept Lead Placeholder)", "Head of Department — Placeholder", "Psychiatry"),
    (1, "Illustrative Contact B (Clinical Director Placeholder)", "Clinical Director — Placeholder", "Psychiatry"),
    (2, "Illustrative Contact C (Consultant Placeholder)", "Consultant — Placeholder", "Neurology"),
    (3, "Illustrative Contact D (Ops Lead Placeholder)", "Department Administrator — Placeholder", "Neurology"),
    (5, "Illustrative Contact E (Practice Lead Placeholder)", "Lead Specialist — Placeholder", "Neuropsychiatry"),
]


def seed_database(db: Session) -> bool:
    """Seed illustrative demo data only if the providers table is currently empty."""
    if db.query(Provider).count() > 0:
        return False

    providers = []
    for name, ptype, city, locality, specs, notes in DEMO_PROVIDERS:
        p = Provider(
            provider_name=name,
            provider_type=ptype,
            city=city,
            locality=locality,
            specializations=specs,
            website=None,
            contact_details="Illustrative Demo — No real contact details stored",
            source_url=None,
            verification_status="Illustrative Demo",
            research_notes=notes,
            is_demo=True,
        )
        db.add(p)
        providers.append(p)
    db.flush()

    doctors = []
    for p_idx, full_name, role_title, specialty in DEMO_DOCTORS:
        d = Doctor(
            provider_id=providers[p_idx].id,
            full_name=full_name,
            role_title=role_title,
            specialty=specialty,
            public_contact="Illustrative placeholder only",
            source_url=None,
            verification_status="Illustrative Demo",
            notes="Synthetic placeholder created solely to demonstrate CRM doctor linking.",
            is_demo=True,
        )
        db.add(d)
        doctors.append(d)
    db.flush()

    # Sample leads with varied transparent scores & stages
    lead_specs = [
        (0, 0, "Meeting Scheduled", ScoringInputs(relevant_specialization="primary", relevant_services="strong", location_suitability="priority_city", provider_type_scale="hospital_or_multi_dept", verified_contact="general_only", relevant_infrastructure="partial"), -6, 3, "DEMO LEAD: Illustrative high-priority hospital lead."),
        (3, 3, "Partnership Discussion", ScoringInputs(relevant_specialization="primary", relevant_services="strong", location_suitability="priority_city", provider_type_scale="hospital_or_multi_dept", verified_contact="verified_department_or_dm", relevant_infrastructure="documented"), -10, 2, "DEMO LEAD: Fully assessed synthetic record for scoring showcase."),
        (5, 4, "Interested", ScoringInputs(relevant_specialization="primary", relevant_services="strong", location_suitability="priority_city", provider_type_scale="mid_clinic_or_centre", verified_contact="general_only", relevant_infrastructure="unknown"), -5, 4, "DEMO LEAD: Infrastructure left 'unknown' to show neutral handling."),
        (1, 1, "Contacted", ScoringInputs(relevant_specialization="primary", relevant_services="partial", location_suitability="priority_city", provider_type_scale="mid_clinic_or_centre", verified_contact="unknown", relevant_infrastructure="unknown"), -4, 5, "DEMO LEAD: Awaiting demo reply."),
        (9, None, "Qualified", ScoringInputs(relevant_specialization="primary", relevant_services="partial", location_suitability="priority_city", provider_type_scale="hospital_or_multi_dept", verified_contact="unknown", relevant_infrastructure="partial"), None, 7, "DEMO LEAD: Qualified on initial criteria; verify contact path."),
        (2, 2, "Contacted", ScoringInputs(relevant_specialization="primary", relevant_services="partial", location_suitability="priority_city", provider_type_scale="solo_or_small", verified_contact="general_only", relevant_infrastructure="unknown"), -7, 6, "DEMO LEAD: Outpatient neurology clinic demo."),
        (10, None, "Researching", ScoringInputs(relevant_specialization="primary", relevant_services="unknown", location_suitability="secondary_city", provider_type_scale="mid_clinic_or_centre", verified_contact="unknown", relevant_infrastructure="unknown"), None, 10, "DEMO LEAD: Bengaluru institute under research."),
        (4, None, "New", ScoringInputs(relevant_specialization="primary", relevant_services="unknown", location_suitability="priority_city", provider_type_scale="solo_or_small", verified_contact="unknown", relevant_infrastructure="unknown"), None, 14, "DEMO LEAD: Newly converted from Market Mapping."),
        (19, None, "New", ScoringInputs(relevant_specialization="unknown", relevant_services="unknown", location_suitability="priority_city", provider_type_scale="unknown", verified_contact="unknown", relevant_infrastructure="unknown"), None, None, "DEMO LEAD: Incomplete data record — missing info flagged, not negatively scored."),
        (18, None, "Not Interested", ScoringInputs(relevant_specialization="none", relevant_services="none", location_suitability="priority_city", provider_type_scale="solo_or_small", verified_contact="none", relevant_infrastructure="none"), -12, None, "DEMO LEAD: Low-overlap general clinic placeholder."),
    ]
    today = date.today()
    leads = []
    for p_idx, d_idx, status, s_inputs, last_off, next_off, notes in lead_specs:
        score, cat, breakdown, missing, expl = calculate_lead_score(s_inputs)
        l = Lead(
            provider_id=providers[p_idx].id,
            doctor_id=doctors[d_idx].id if d_idx is not None else None,
            lead_status=status,
            priority_score=score,
            priority_category=cat,
            scoring_inputs=s_inputs.model_dump(),
            score_breakdown=breakdown,
            missing_info=missing,
            score_explanation=expl,
            assigned_notes=notes,
            last_contact_date=(today + timedelta(days=last_off)) if last_off is not None else None,
            next_follow_up_date=(today + timedelta(days=next_off)) if next_off is not None else None,
            is_demo=True,
        )
        db.add(l)
        leads.append(l)
    db.flush()

    # Sample research reports (deterministic fallback, strictly from record)
    for p_idx in (0, 1, 5):
        p = providers[p_idx]
        res = analyze_provider(p)
        db.add(
            ProviderResearch(
                provider_id=p.id,
                model_used=res["model_used"],
                is_ai_generated=res["is_ai_generated"],
                provider_overview=res["provider_overview"],
                identified_specializations=res["identified_specializations"],
                relevant_departments=res["relevant_departments"],
                brain_health_relevance=res["brain_health_relevance"],
                partnership_considerations=res["partnership_considerations"],
                missing_information=res["missing_information"],
                suggested_next_steps=res["suggested_next_steps"],
                verified_facts=res["verified_facts"],
                assumptions_and_hypotheses=res["assumptions_and_hypotheses"],
                raw_json={**res["raw_json"], "fallback_reason": res.get("fallback_reason")},
                disclaimer=res["disclaimer"],
                is_demo=True,
            )
        )

    # Sample outreach drafts
    sample_outreach = [
        (
            providers[0].id,
            leads[0].id,
            doctors[0].id,
            "Illustrative Contact A (Dept Lead Placeholder)",
            providers[0].provider_name,
            "Psychiatry",
            "Email",
            "Request a 15-minute exploratory conversation on outpatient psychiatry workflows.",
            "Illustrative provider record listing Psychiatry and Neurology.",
            "Brief intro: exploring Psychiatry workflow perspectives (DEMO DRAFT)",
            "Dear Illustrative Contact A,\n\n[DEMO DRAFT — NOT SENT]\n\nI am reaching out as part of an exploratory market research initiative on outpatient Psychiatry workflows. I would appreciate learning how your team evaluates new workflow-supporting tools without making assumptions about fit.\n\nWould you be open to a brief 15-minute introductory call?\n\nWarm regards,\n[Your Name]",
            "Sent (Logged)",
        ),
        (
            providers[1].id,
            leads[3].id,
            doctors[1].id,
            "Illustrative Contact B (Clinical Director Placeholder)",
            providers[1].provider_name,
            "Psychiatry, Clinical Psychology",
            "WhatsApp",
            "Short introductory follow-up requesting permission to share a one-page overview.",
            "Illustrative Mental Health Centre record.",
            None,
            "Hello Illustrative Contact B, [DEMO DRAFT — NOT SENT] I'm doing brief research on outpatient mental health workflows. May I share a concise one-page overview via email, or is there another colleague I should reach out to? Thank you. – [Your Name]",
            "Draft",
        ),
        (
            providers[5].id,
            leads[2].id,
            doctors[4].id,
            "Illustrative Contact E (Practice Lead Placeholder)",
            providers[5].provider_name,
            "Neuropsychiatry",
            "LinkedIn",
            "Connect to discuss practical considerations for evaluating portable brain health technologies.",
            "Illustrative Neuropsychiatry outpatient unit.",
            "Connecting re: Neuropsychiatry workflow perspectives (DEMO)",
            "Hi Illustrative Contact E, [DEMO DRAFT — NOT SENT] Reaching out as part of healthcare market research on outpatient neuropsychiatry workflows. Would you be open to a brief introductory exchange? Thanks for your time. – [Your Name]",
            "Ready",
        ),
    ]
    for p_id, l_id, d_id, rec, pname, spec, ch, purp, vctx, subj, body, st in sample_outreach:
        db.add(
            Outreach(
                provider_id=p_id,
                lead_id=l_id,
                doctor_id=d_id,
                recipient_name=rec,
                provider_name=pname,
                specialty=spec,
                channel=ch,
                purpose=purp,
                verified_context=vctx,
                subject_line=subj,
                message_body=body,
                status=st,
                model_used="demo-seed",
                is_ai_generated=False,
                is_demo=True,
            )
        )

    # Sample GTM Experiments (clearly labelled DEMO / SIMULATED DATA)
    exp1 = Experiment(
        name="[DEMO] Tech-Focused vs Clinical Workflow Outreach",
        hypothesis="A clinical workflow-focused outreach message may generate more doctor responses than a technology-focused message.",
        target_audience="Illustrative cohort: Psychiatry & Neurology outpatient department leads",
        channel="Email",
        status="Completed",
        start_date=today - timedelta(days=28),
        end_date=today - timedelta(days=7),
        notes="SIMULATED DEMO DATA ONLY. These numbers are illustrative placeholders for testing rate calculations and Recharts visualizations — NOT real outreach outcomes.",
        is_demo=True,
    )
    db.add(exp1)
    db.flush()
    db.add(
        ExperimentResult(
            experiment_id=exp1.id,
            variant_label="Variant A",
            variant_description="Technology-focused message highlighting portable neuromodulation hardware specs.",
            messages_sent=30,
            responses=4,
            positive_responses=2,
            meetings_scheduled=1,
            recorded_date=today - timedelta(days=7),
            notes="Simulated demo figures (not real outreach).",
            is_demo=True,
        )
    )
    db.add(
        ExperimentResult(
            experiment_id=exp1.id,
            variant_label="Variant B",
            variant_description="Clinical workflow-focused message asking about outpatient evaluation priorities and time constraints.",
            messages_sent=30,
            responses=9,
            positive_responses=6,
            meetings_scheduled=3,
            recorded_date=today - timedelta(days=7),
            notes="Simulated demo figures (not real outreach).",
            is_demo=True,
        )
    )

    exp2 = Experiment(
        name="[DEMO] Email vs LinkedIn Introductory Touchpoint",
        hypothesis="Concise LinkedIn notes may earn a higher initial reply rate than cold email for private specialty clinic directors.",
        target_audience="Illustrative cohort: Private psychiatry clinic owners & directors",
        channel="Email vs LinkedIn",
        status="Active",
        start_date=today - timedelta(days=14),
        end_date=today + timedelta(days=7),
        notes="SIMULATED DEMO DATA ONLY. Replace with actual tracked cohort counts during real outreach.",
        is_demo=True,
    )
    db.add(exp2)
    db.flush()
    db.add(
        ExperimentResult(
            experiment_id=exp2.id,
            variant_label="Variant A (Email)",
            variant_description="Standard introductory email with low-pressure 15-minute call request.",
            messages_sent=25,
            responses=3,
            positive_responses=1,
            meetings_scheduled=0,
            recorded_date=today - timedelta(days=2),
            notes="Simulated demo figures.",
            is_demo=True,
        )
    )
    db.add(
        ExperimentResult(
            experiment_id=exp2.id,
            variant_label="Variant B (LinkedIn)",
            variant_description="Short connection note focused on learning workflow perspectives.",
            messages_sent=25,
            responses=6,
            positive_responses=4,
            meetings_scheduled=2,
            recorded_date=today - timedelta(days=2),
            notes="Simulated demo figures.",
            is_demo=True,
        )
    )

    db.commit()
    return True
