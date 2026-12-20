"""
NeuroReach AI — Google Gemini API Service (official google-genai SDK)

Handles:
1. Structured JSON Provider Research (Module B)
2. Lead Score Narrative Explanation (Module C — never alters numerical score)
3. Outreach Draft Generation (Module D — Email, WhatsApp, LinkedIn)
4. GTM Experiment Analysis (Module E — observed data only, no fabrication)

If GEMINI_API_KEY is missing or an API error occurs, returns a clearly labelled,
deterministic, honest fallback response so the application remains usable offline.
"""

import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.config import get_settings

DISCLAIMER_RESEARCH = (
    "Experimental research summary generated strictly from the supplied provider record. "
    "Not a medical or clinical recommendation, and does not certify suitability for EASE without independent verification."
)


def _get_genai_client():
    settings = get_settings()
    if not settings.gemini_api_key or not settings.gemini_api_key.strip():
        return None, None, "GEMINI_API_KEY is not configured in the backend environment."
    try:
        from google import genai
        client = genai.Client(api_key=settings.gemini_api_key.strip())
        return client, settings.gemini_model, None
    except Exception as exc:
        return None, None, f"Failed to initialize google-genai client: {exc}"


def _extract_json(text: str) -> Optional[Dict[str, Any]]:
    if not text:
        return None
    cleaned = text.strip()
    # Strip markdown code fences if present
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
    return None


def gemini_status() -> Dict[str, Any]:
    settings = get_settings()
    configured = bool(settings.gemini_api_key and settings.gemini_api_key.strip())
    return {
        "configured": configured,
        "model": settings.gemini_model if configured else "fallback-deterministic",
        "sdk": "google-genai",
        "mode": "live" if configured else "offline_fallback",
    }


def analyze_provider(provider) -> Dict[str, Any]:
    """Module B: Produce structured JSON research strictly from supplied provider fields."""
    now_iso = datetime.now(timezone.utc).isoformat()
    supplied_record = {
        "provider_name": provider.provider_name,
        "provider_type": provider.provider_type,
        "city": provider.city,
        "locality": provider.locality or "Unknown",
        "specializations": provider.specializations or "Unknown",
        "website": provider.website or "Unknown",
        "contact_details": provider.contact_details or "Unknown",
        "source_url": provider.source_url or "Unknown",
        "verification_status": provider.verification_status,
        "research_notes": provider.research_notes or "Unknown",
        "is_demo_record": bool(provider.is_demo),
    }

    client, model_name, init_error = _get_genai_client()
    if client:
        prompt = f"""
You are a healthcare market research analyst assisting a startup's business development team.
Analyze ONLY the JSON provider record supplied below.

STRICT RULES:
1. Do NOT invent services, doctors, departments, equipment, accreditations, or facts not present in the record.
2. Use "Unknown" when information is missing or unavailable.
3. Clearly separate verified/supplied facts from assumptions/hypotheses.
4. Do NOT make medical or clinical recommendations.
5. Do NOT claim the provider is suitable for Marbles Health's EASE system without verification.
6. Return ONLY valid JSON matching the exact schema below.

SUPPLIED RECORD:
{json.dumps(supplied_record, indent=2)}

REQUIRED JSON SCHEMA:
{{
  "provider_overview": "string (concise factual summary of only supplied info; note if illustrative demo)",
  "identified_specializations": ["string", ...],
  "relevant_departments": ["string (only if explicitly present in record, otherwise 'Unknown')"],
  "brain_health_relevance": "string (hypothesis framed strictly from supplied specializations, never claim confirmed suitability)",
  "partnership_considerations": "string (business development considerations to verify; avoid clinical claims)",
  "missing_information": ["string", ...],
  "suggested_next_steps": ["string", ...],
  "verified_facts": ["string (directly stated in record)", ...],
  "assumptions_and_hypotheses": ["string (clearly labelled hypotheses requiring verification)", ...]
}}
"""
        try:
            from google.genai import types
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    response_mime_type="application/json",
                ),
            )
            parsed = _extract_json(response.text or "")
            if parsed and isinstance(parsed, dict) and parsed.get("provider_overview"):
                parsed.setdefault("identified_specializations", ["Unknown"])
                parsed.setdefault("relevant_departments", ["Unknown"])
                parsed.setdefault("missing_information", [])
                parsed.setdefault("suggested_next_steps", [])
                parsed.setdefault("verified_facts", [])
                parsed.setdefault("assumptions_and_hypotheses", [])
                return {
                    "model_used": model_name,
                    "is_ai_generated": True,
                    "research_date": now_iso,
                    "provider_overview": str(parsed.get("provider_overview", "Unknown")),
                    "identified_specializations": [str(x) for x in parsed.get("identified_specializations", [])],
                    "relevant_departments": [str(x) for x in parsed.get("relevant_departments", [])],
                    "brain_health_relevance": str(parsed.get("brain_health_relevance", "Unknown")),
                    "partnership_considerations": str(parsed.get("partnership_considerations", "Unknown")),
                    "missing_information": [str(x) for x in parsed.get("missing_information", [])],
                    "suggested_next_steps": [str(x) for x in parsed.get("suggested_next_steps", [])],
                    "verified_facts": [str(x) for x in parsed.get("verified_facts", [])],
                    "assumptions_and_hypotheses": [str(x) for x in parsed.get("assumptions_and_hypotheses", [])],
                    "raw_json": parsed,
                    "disclaimer": DISCLAIMER_RESEARCH,
                    "fallback_reason": None,
                }
            fallback_reason = "Gemini returned unparseable JSON; using structured deterministic fallback."
        except Exception as exc:
            fallback_reason = f"Gemini API error ({exc}); using structured deterministic fallback."
    else:
        fallback_reason = init_error

    # Deterministic, strictly record-grounded fallback
    specs = [s.strip() for s in (provider.specializations or "").split(",") if s.strip() and s.strip().lower() != "unknown"]
    if not specs:
        specs = ["Unknown"]

    dept_keywords = ["psychiatry", "neurology", "neuropsychiatry", "psychology", "rehabilitation", "behavioural", "behavioral"]
    inferred_depts = [s for s in specs if any(k in s.lower() for k in dept_keywords)]
    relevant_depts = inferred_depts if inferred_depts else ["Unknown"]

    missing: List[str] = []
    if not provider.locality or provider.locality.lower() == "unknown":
        missing.append("Locality / exact street address is Unknown.")
    if not provider.website or provider.website.lower() == "unknown":
        missing.append("Official provider website is Unknown.")
    if not provider.contact_details or provider.contact_details.lower() == "unknown":
        missing.append("Publicly verifiable contact details are Unknown.")
    if not provider.source_url or provider.source_url.lower() == "unknown":
        missing.append("Primary public source URL for verification is missing.")
    if not provider.research_notes or not provider.research_notes.strip():
        missing.append("Qualitative service catalog and outpatient workflow notes are Unknown.")
    missing.append("Named department head / institutional decision-maker is Unknown (verify via official directory).")
    missing.append("Existing neuromodulation or brain health device infrastructure is Unknown.")

    verified_facts = [
        f"Provider Name: {provider.provider_name}",
        f"Provider Type: {provider.provider_type}",
        f"City / Locality: {provider.city} / {provider.locality or 'Unknown'}",
        f"Listed Specializations: {', '.join(specs)}",
        f"Verification Status: {provider.verification_status}",
    ]
    if provider.source_url:
        verified_facts.append(f"Recorded Source URL: {provider.source_url}")
    if provider.is_demo:
        verified_facts.append("Dataset Flag: Illustrative DEMO record (not a real hospital or verified contact).")

    has_primary_spec = any(k in (provider.specializations or "").lower() for k in ["psychiatry", "neurology", "neuropsychiatry"])
    brain_health_rel = (
        f"Hypothesis (unverified): Because the supplied record lists {', '.join(specs)}, "
        "there may be conceptual overlap with brain health or mental healthcare workflows. "
        "Actual patient services, department scope, and relevance to portable neuromodulation cannot be confirmed from this record alone."
        if has_primary_spec
        else "Unknown / Requires Verification: Supplied specializations do not confirm direct psychiatry or neurology programs. Further public research is needed."
    )

    partnership_text = (
        "Key business development considerations to verify before outreach: "
        "(1) Whether the institution runs dedicated outpatient brain health/psychiatry clinics; "
        "(2) Who owns innovation or clinical operations evaluation; "
        "(3) Whether research, pilot, or standard procurement pathways apply. "
        "No commercial suitability or clinical fit is assumed."
    )

    assumptions = [
        "Hypothesis: Listed specializations may correspond to an active outpatient department (unverified until checked against official website/directory).",
        "Assumption: Institutional evaluation processes typically involve both clinical leadership and operations/admin stakeholders.",
        f"Fallback Mode Notice: {fallback_reason}",
    ]

    next_steps = [
        "Confirm official website, department pages, and service scope via public sources and record the source URL.",
        "Verify whether the institution has published department contacts or academic/clinical leadership.",
        "Check if outpatient psychiatry, neurology, or rehabilitation workflows are publicly documented.",
        "Update the verification status and Lead Scoring inputs once missing fields are verified.",
    ]

    demo_prefix = "[ILLUSTRATIVE DEMO RECORD] " if provider.is_demo else ""
    overview = (
        f"{demo_prefix}{provider.provider_name} is recorded as a '{provider.provider_type}' in "
        f"{provider.city} (Locality: {provider.locality or 'Unknown'}). "
        f"Listed specializations: {', '.join(specs)}. Verification status: {provider.verification_status}. "
        + (f"Notes supplied: {provider.research_notes}" if provider.research_notes else "No additional research notes were supplied.")
    )

    raw_json = {
        "provider_overview": overview,
        "identified_specializations": specs,
        "relevant_departments": relevant_depts,
        "brain_health_relevance": brain_health_rel,
        "partnership_considerations": partnership_text,
        "missing_information": missing,
        "suggested_next_steps": next_steps,
        "verified_facts": verified_facts,
        "assumptions_and_hypotheses": assumptions,
    }

    return {
        "model_used": "fallback-deterministic",
        "is_ai_generated": False,
        "research_date": now_iso,
        **raw_json,
        "raw_json": raw_json,
        "disclaimer": DISCLAIMER_RESEARCH,
        "fallback_reason": fallback_reason,
    }


def explain_lead_score(provider_name: str, priority_score: float, category: str, breakdown: Dict[str, Any], missing_info: List[str]) -> Dict[str, Any]:
    """Module C: Optional Gemini narrative explanation. Never alters numerical score."""
    client, model_name, init_error = _get_genai_client()
    if client:
        prompt = f"""
You are a startup business development analyst. Write a concise (3-4 sentences) neutral explanation of the rule-based lead prioritization score below.

STRICT RULES:
- Do NOT change, dispute, or propose a different numerical score. Keep the exact score {priority_score:.0f}/100.
- Emphasize that missing/'Unknown' criteria are NOT negative evidence.
- State briefly that this is an experimental business prioritization score, not a clinical suitability assessment.

Provider: {provider_name}
Score: {priority_score:.0f}/100 ({category})
Breakdown: {json.dumps(breakdown, indent=2)}
Missing Info: {json.dumps(missing_info, indent=2)}
"""
        try:
            from google.genai import types
            resp = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.2),
            )
            text = (resp.text or "").strip()
            if text:
                return {"explanation": text, "model_used": model_name, "is_ai_generated": True, "fallback_reason": None}
        except Exception as exc:
            init_error = f"Gemini API error ({exc})"

    assessed_count = sum(1 for v in breakdown.values() if v.get("assessed"))
    top_drivers = [
        f"{v['label']} ({v['points_awarded']}/{v['max_points']})"
        for v in breakdown.values()
        if v.get("assessed") and v.get("points_awarded", 0) > 0
    ]
    drivers_str = ", ".join(top_drivers[:3]) if top_drivers else "no positive scored criteria yet"
    msg = (
        f"{provider_name} currently scores {priority_score:.0f}/100 ({category}) under the rule-based business prioritization framework "
        f"with {assessed_count}/6 criteria assessed. Primary score contributors: {drivers_str}. "
        f"{len(missing_info)} criterion/criteria are marked 'Unknown' and are excluded from negative judgment until verified. "
        f"This is an experimental business prioritization output, not a clinical suitability evaluation."
    )
    return {"explanation": msg, "model_used": "fallback-deterministic", "is_ai_generated": False, "fallback_reason": init_error}


def generate_outreach_draft(
    recipient_name: str,
    provider_name: str,
    specialty: str,
    channel: str,
    purpose: str,
    verified_context: str = "",
    variation_seed: int = 0,
) -> Dict[str, Any]:
    """Module D: Generate respectful, compliant outreach draft for Email, WhatsApp, or LinkedIn."""
    compliance_notes = [
        "Avoids exaggerated clinical claims or unverified treatment effectiveness statements.",
        "Does not imply an existing prior relationship.",
        "Draft only — review manually before sending. Auto-sending is intentionally disabled.",
    ]

    length_guidance = {
        "Email": "Concise professional email (100-150 words) including a crisp subject line.",
        "WhatsApp": "Brief, respectful WhatsApp introduction (50-80 words, no subject line, plain conversational text).",
        "LinkedIn": "Polite LinkedIn message/InMail (65-100 words, concise subject optional).",
    }.get(channel, "Concise professional message.")

    tone_variants = [
        "clinical workflow discovery angle",
        "institutional research & pilot feedback angle",
        "brief introductory learning conversation angle",
    ]
    angle = tone_variants[variation_seed % len(tone_variants)]

    client, model_name, init_error = _get_genai_client()
    if client:
        prompt = f"""
Draft a respectful, concise B2B healthcare introductory message for manual review.

Inputs:
- Recipient Name / Role: {recipient_name}
- Organization / Provider: {provider_name}
- Specialty: {specialty}
- Channel: {channel} ({length_guidance})
- Purpose of Communication: {purpose}
- Verified Context (ONLY reference facts here): {verified_context or "None provided — keep intro general and do not assume details."}
- Emphasis Angle: {angle}

STRICT COMPLIANCE RULES:
1. Do NOT make exaggerated clinical claims or state treatment effectiveness as proven fact.
2. Do NOT claim the provider is suitable for any device or treatment.
3. Do NOT pretend there is an existing relationship or mutual acquaintance.
4. Do NOT fabricate services or facts absent from Verified Context.
5. Include a clear, low-pressure call to action (e.g., 15-minute introductory call or brief email reply).
6. Return ONLY valid JSON with keys: "subject_line" (string or null for WhatsApp), "message_body" (string).
"""
        try:
            from google.genai import types
            resp = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.55,
                    response_mime_type="application/json",
                ),
            )
            parsed = _extract_json(resp.text or "")
            if parsed and parsed.get("message_body"):
                return {
                    "subject_line": parsed.get("subject_line") if channel != "WhatsApp" else None,
                    "message_body": str(parsed["message_body"]).strip(),
                    "model_used": model_name,
                    "is_ai_generated": True,
                    "compliance_notes": compliance_notes,
                    "fallback_reason": None,
                }
            init_error = "Gemini returned unparseable JSON; using structured template fallback."
        except Exception as exc:
            init_error = f"Gemini API error ({exc}); using structured template fallback."

    # Clean, compliant deterministic template fallback
    ctx_clean = verified_context.strip().rstrip(".")
    ctx_line = f" Based on publicly noted information ({ctx_clean})," if ctx_clean else ""
    salutation = recipient_name.strip() if recipient_name and recipient_name.lower() != "unknown" else "Doctor"

    if channel == "Email":
        subjects = [
            f"Brief intro: exploring {specialty} workflow perspectives at {provider_name}",
            f"Introductory conversation — brain health workflow research ({provider_name})",
            f"Request for a brief perspective on {specialty} operations",
        ]
        subject = subjects[variation_seed % len(subjects)]
        if variation_seed % 3 == 0:
            body = (
                f"Dear {salutation},\n\n"
                f"I hope this message finds you well. I am reaching out to the {specialty} team at {provider_name} "
                f"as part of an exploratory market research initiative on outpatient {specialty} workflows in India."
                f"{ctx_line} we are speaking with healthcare leaders to understand how teams currently evaluate new "
                f"workflow-supporting brain health technologies.\n\n"
                f"Purpose of reaching out: {purpose.strip()}\n\n"
                f"I am not asking for any commitment — if you are open to it, would you be available for a brief 15-minute "
                f"introductory conversation next week, or could you point me to the appropriate colleague on your team?\n\n"
                f"Thank you for your time and consideration.\n\n"
                f"Warm regards,\n[Your Name]\n[Role / Organization]\n[Contact Details]"
            )
        elif variation_seed % 3 == 1:
            body = (
                f"Dear {salutation},\n\n"
                f"We are conducting structured research on how {specialty} teams at institutions like {provider_name} "
                f"approach operational readiness and evaluation for emerging brain health tools.{ctx_line} your perspective "
                f"would be genuinely helpful in shaping a grounded understanding of real clinical workflows.\n\n"
                f"Specifically: {purpose.strip()}\n\n"
                f"Would you be open to a short 15-minute call at a time convenient for you, or sharing who best handles "
                f"initial exploratory discussions?\n\n"
                f"Best regards,\n[Your Name]\n[Role / Organization]\n[Contact Details]"
            )
        else:
            body = (
                f"Dear {salutation},\n\n"
                f"I am writing to introduce myself briefly regarding {purpose.strip()} at {provider_name}.{ctx_line} "
                f"we are learning from {specialty} clinicians and administrators about practical challenges in adopting "
                f"non-invasive, software-assisted workflows — without making assumptions about what fits your institution.\n\n"
                f"If relevant, may I send a one-page overview or schedule a concise 10–15 minute intro call?\n\n"
                f"Kind regards,\n[Your Name]\n[Role / Organization]\n[Contact Details]"
            )
    elif channel == "WhatsApp":
        subject = None
        if variation_seed % 2 == 0:
            body = (
                f"Hello {salutation}, apologies for the unscheduled message. I'm reaching out regarding {purpose.strip()} "
                f"for {specialty} teams like {provider_name}.{ctx_line} I'm speaking with clinicians briefly to understand "
                f"real-world workflow needs (no sales pitch or assumptions). Would you be open to a quick 10-min intro call "
                f"or preferring an email overview? Thank you. – [Your Name]"
            )
        else:
            body = (
                f"Hi {salutation}, hope you're having a good week. I'm doing market research with {specialty} professionals "
                f"and wanted to ask if I may share a short note about {purpose.strip()}.{ctx_line} If there's a better "
                f"contact at {provider_name}, I'd gladly reach out there instead. Thanks! – [Your Name]"
            )
    else:  # LinkedIn
        subject = f"Connecting re: {specialty} workflow perspectives"
        body = (
            f"Hi {salutation}, I'm reaching out to connect as part of exploratory healthcare research focused on "
            f"{specialty} workflows and institutional adoption considerations.{ctx_line} Purpose: {purpose.strip()}\n\n"
            f"No assumptions about current priorities — would you be open to a brief introductory exchange or pointing me "
            f"to the right colleague at {provider_name}? Thanks for your time. – [Your Name]"
        )

    return {
        "subject_line": subject,
        "message_body": body,
        "model_used": "fallback-template",
        "is_ai_generated": False,
        "compliance_notes": compliance_notes,
        "fallback_reason": init_error,
    }


def analyze_experiment_results(experiment, formatted_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Module E: Analyze observed experiment variants honestly without inventing data or claiming significance."""
    now_iso = datetime.now(timezone.utc).isoformat()
    payload = {
        "experiment_name": experiment.name,
        "hypothesis": experiment.hypothesis,
        "target_audience": experiment.target_audience,
        "channel": experiment.channel,
        "is_demo_data": bool(experiment.is_demo),
        "variants": formatted_results,
    }

    client, model_name, init_error = _get_genai_client()
    if client:
        prompt = f"""
You are a startup growth & experimentation analyst reviewing a small GTM outreach experiment.
Analyze ONLY the observed metrics provided below.

STRICT RULES:
1. Do NOT invent results, percentages, or p-values.
2. Do NOT claim statistical significance unless sample sizes are genuinely large (typically small outreach samples <100 per variant are directional only).
3. Explicitly note if is_demo_data is true.
4. Return ONLY valid JSON with these exact keys:
{{
  "observed_winner": "string",
  "summary": "string",
  "possible_reasons": ["string", ...],
  "limitations": ["string", ...],
  "recommended_next_experiment": "string"
}}

DATA:
{json.dumps(payload, indent=2)}
"""
        try:
            from google.genai import types
            resp = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.25,
                    response_mime_type="application/json",
                ),
            )
            parsed = _extract_json(resp.text or "")
            if parsed and parsed.get("observed_winner"):
                return {
                    **parsed,
                    "model_used": model_name,
                    "is_ai_generated": True,
                    "analyzed_at": now_iso,
                    "fallback_reason": None,
                }
            init_error = "Gemini returned unparseable JSON; using deterministic experiment analysis."
        except Exception as exc:
            init_error = f"Gemini API error ({exc}); using deterministic experiment analysis."

    # Deterministic, honest analysis
    valid_variants = [v for v in formatted_results if v.get("messages_sent", 0) > 0]
    if not valid_variants:
        return {
            "observed_winner": "Insufficient data",
            "summary": "No outreach messages have been recorded yet for this experiment, so variants cannot be compared.",
            "possible_reasons": ["Outcome logging has not yet started."],
            "limitations": ["Zero messages sent across all variants."],
            "recommended_next_experiment": "Execute an initial small batch (e.g., 20–30 verified contacts per variant) and log actual responses before interpreting results.",
            "model_used": "fallback-deterministic",
            "is_ai_generated": False,
            "analyzed_at": now_iso,
            "fallback_reason": init_error,
        }

    ranked = sorted(
        valid_variants,
        key=lambda v: (v["positive_response_rate"], v["response_rate"], v["meeting_conversion_rate"]),
        reverse=True,
    )
    top = ranked[0]
    total_sent = sum(v["messages_sent"] for v in valid_variants)

    if len(ranked) >= 2 and ranked[0]["positive_response_rate"] == ranked[1]["positive_response_rate"] and ranked[0]["response_rate"] == ranked[1]["response_rate"]:
        winner = f"Tie between {ranked[0]['variant_label']} and {ranked[1]['variant_label']} (observed)"
    else:
        winner = (
            f"{top['variant_label']} ({top['response_rate']}% response rate, "
            f"{top['positive_response_rate']}% positive, {top['meeting_conversion_rate']}% meetings)"
        )

    demo_note = " Note: This analysis reflects ILLUSTRATIVE DEMO DATA — not real doctor outreach results." if experiment.is_demo else ""
    summary = (
        f"Across {len(valid_variants)} active variant(s) and {total_sent} total messages recorded, "
        f"{top['variant_label']} showed the strongest observed performance in this dataset.{demo_note}"
    )

    possible_reasons = [
        f"Hypothesis context: '{experiment.hypothesis}' — messaging alignment with the target audience's immediate priorities may influence reply propensity.",
        "Timing, subject line clarity, sender credibility, or channel norms can also drive observed differences independently of message angle.",
    ]

    limitations = [
        f"Total sample size is {total_sent} messages across {len(valid_variants)} variant(s) — results should be treated as directional only, not statistically conclusive.",
        "Uncontrolled confounders (day of week, recipient seniority, institution type, follow-up cadence) may bias comparisons.",
    ]
    if experiment.is_demo:
        limitations.insert(0, "DATA IS SIMULATED / DEMO ONLY — never cite these rates as validated real-world conversion benchmarks.")

    recommended_next = (
        f"Re-test the leading message framing ({top['variant_label']}) on a fresh, stratified cohort of verified contacts while holding channel, "
        "send window, and follow-up timing constant; track both reply rate and qualitative objection reasons."
    )

    return {
        "observed_winner": winner,
        "summary": summary,
        "possible_reasons": possible_reasons,
        "limitations": limitations,
        "recommended_next_experiment": recommended_next,
        "model_used": "fallback-deterministic",
        "is_ai_generated": False,
        "analyzed_at": now_iso,
        "fallback_reason": init_error,
    }
