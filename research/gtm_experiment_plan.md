# NeuroReach AI — GTM Experiment Plan

**Document Status:** Proposed Experimental Protocol (Pre-Execution)  
**Target Market:** Hyderabad Metro (Initial Pilot Cohort — Psychiatry & Neurology Institutions)  
**Prepared:** December 20, 2026  

> **Ethics & Data Integrity Notice:** All experiments below are *proposed designs*. No doctors or hospitals have been contacted as part of this project. Sample figures loaded inside the NeuroReach AI web application are explicitly labelled `DEMO DATA` and must never be cited as actual outcomes.

---

## Core Tracking Formulas

All experiments logged inside **Module E (GTM Experiment Tracker)** compute rates deterministically in Python:

- **Response Rate** = `(Responses / Messages Sent) × 100`
- **Positive Response Rate** = `(Positive Responses / Messages Sent) × 100`
- **Meeting Conversion Rate** = `(Meetings Scheduled / Messages Sent) × 100`

*(Positive response definition: a reply expressing openness to learn more, share feedback, refer to the right decision-maker, or schedule a conversation — excluding polite declines and out-of-office auto-replies.)*

---

## Experiment 1: Technology-Focused vs. Clinical Workflow-Focused Messaging

- **Hypothesis:** A clinical workflow-focused outreach message (asking how outpatient teams evaluate workflow-supporting brain health tools and addressing time/follow-up constraints) will generate a higher positive response rate than a technology-focused message emphasizing hardware specifications.
- **Target Group:** Verified Psychiatry department leads and outpatient clinic directors in Hyderabad (randomly stratified by facility type: Hospital vs. Mental Health Centre).
- **Independent Variable:** Primary message framing in the opening paragraph:
  - **Variant A (Technology-Focused):** Leads with portable neuromodulation + EEG platform capabilities.
  - **Variant B (Clinical Workflow-Focused):** Leads with operational discovery — outpatient evaluation bottlenecks, documentation effort, and clinician oversight.
- **Controlled Variables:** Channel (Email), sender identity/signature, send window (Tue–Thu, 10:00–12:00 IST), follow-up cadence (1 polite follow-up after 5 business days), call-to-action (15-minute exploratory call).
- **Suggested Cohort Size:** Minimum 30 verified contacts per variant (60 total) for an initial directional signal; recognize that statistical power requires larger samples (e.g., 150–250+ per variant for modest effect sizes).
- **Metrics:** Response Rate, Positive Response Rate, Meeting Conversion Rate, Referral Rate (directed to another stakeholder).
- **Success Criteria (Directional):** Variant B outperforms Variant A by ≥ 5 percentage points on Positive Response Rate or yields ≥ 2× meetings scheduled without increasing opt-out/unsubscribe complaints.
- **Limitations:** Small initial cohort limits statistical significance; individual doctor familiarity with neuromodulation varies widely; subject-line curiosity may confound framing effects.

---

## Experiment 2: Email vs. Structured Phone-Follow-Up / Multi-Channel Outreach

- **Hypothesis:** Adding a brief, respectful receptionist/department-desk phone verification + follow-up call after an introductory email will yield higher decision-maker reach and meeting conversion than email-only outreach.
- **Target Group:** Multispecialty hospitals and specialized mental health centres in Hyderabad where only a general public reception/department contact is publicly listed.
- **Independent Variable:** Outreach sequence channel:
  - **Variant A (Email-Only):** Introductory email + Day 5 follow-up email.
  - **Variant B (Email + Structured Phone Follow-Up):** Introductory email + Day 3 polite administrative call asking whether the message reached the right department coordinator / preferred meeting channel.
- **Controlled Variables:** Identical message content (using the winning framing from Experiment 1), identical provider tier mix.
- **Suggested Cohort Size:** 25 institutions per variant (50 total).
- **Metrics:** Right-Person Contact Rate, Response Rate, Positive Response Rate, Meeting Conversion Rate, Time/Effort per Scheduled Meeting (minutes spent by BD intern).
- **Success Criteria (Directional):** Variant B achieves ≥ 2× Meeting Conversion Rate *and* stays within a sustainable intern effort budget (e.g., ≤ 90 minutes of outreach work per scheduled meeting).
- **Limitations:** Gatekeeper variability at corporate vs. standalone hospitals; caller communication skill affects Variant B results; strictly comply with clinic hours and never interrupt clinical duty.

---

## Experiment 3: Introductory Value Proposition Framing

- **Hypothesis:** Positioning the initial meeting as a **"Clinical Workflow Feedback & Research Session"** (low-pressure discovery) will outperform positioning it as a **"Product Demo & Institutional Pilot Overview"** (solution pitch).
- **Target Group:** Mid-sized private psychiatry clinics and neuropsychiatry centres in Hyderabad (excluding cohorts already contacted in Experiments 1–2 to prevent contamination).
- **Independent Variable:** Stated purpose & CTA value proposition:
  - **Variant A (Product Demo / Pilot Pitch):** "Would you be open to a 15-minute product walkthrough and overview of how clinics run supervised protocols?"
  - **Variant B (Research & Workflow Discovery):** "We are documenting how psychiatry teams evaluate non-invasive adjunct options — would you spare 15 minutes to share your candid perspective (no sales pitch)?"
- **Controlled Variables:** Channel (WhatsApp or LinkedIn, matching recipient's publicly preferred channel), length (< 90 words), sender signature, no clinical efficacy claims in either variant.
- **Suggested Cohort Size:** 25 contacts per variant (50 total).
- **Metrics:** Positive Response Rate, Meeting Conversion Rate, *Post-Meeting Qualification Rate* (critical guardrail — ensures discovery calls don't inflate meetings with zero commercial interest!).
- **Success Criteria (Directional):** Variant B increases Meeting Conversion Rate by ≥ 4 percentage points while maintaining ≥ 40% post-meeting qualification (openness to a follow-up technical briefing).
- **Limitations:** Selection bias (research-friendly doctors may reply without budget/procurement intent); post-meeting qualification must be scored consistently using a predefined rubric.

---

## Operational Cadence & Weekly Review

1. **Before launch:** Verify every recipient's organization and public source URL; confirm zero duplicate contacts across experiments.
2. **During execution:** Log sent counts, reply classifications, and qualitative objection themes (e.g., *regulatory questions*, *clinical evidence requests*, *time constraints*, *cost/CapEx*, *existing rTMS/ECT setup*).
3. **Post-cohort review:** Enter exact counts into **NeuroReach AI → Module E**, review automated conversion charts, run the Experiment Analysis tool, and explicitly document confounders and sample-size caveats before deciding the next iteration.
