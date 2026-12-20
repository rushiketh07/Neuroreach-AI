# NeuroReach AI — Healthcare Market Research Report

**Title:** Mapping the Indian Brain Health & Neuromodulation Ecosystem: Initial Research Brief (Hyderabad Pilot Market)  
**Date of Research & Access:** December 20, 2026  
**Prepared as Companion Deliverable for:** *NeuroReach AI* (Founders Office Intern – Execution & Experiments Portfolio Prototype)  

> **Important Disclaimers:**
> - **Independent Research Prototype:** NeuroReach AI is an independent portfolio project created to demonstrate structured market research, AI workflow engineering, and go-to-market (GTM) experimentation. It is **not** an official Marbles Health product, and Marbles Health does not endorse or use this software.
> - **No Clinical Recommendations:** This report discusses market structure, public health burden, regulatory categories, and business development workflows. It does **not** make clinical recommendations or assess patient suitability for any device or therapy.
> - **Research Integrity:** No doctors or hospitals have been contacted. Real institution records below contain only publicly verifiable information with source URLs; no personal contact numbers or doctor emails were fabricated or scraped. Any simulated metrics shown inside the NeuroReach AI software UI are explicitly tagged `DEMO DATA`.

---

## 1. Executive Summary

India faces a structural mismatch between its rising mental and neurological health burden and the availability of specialist clinicians. Landmark public health studies — including the National Mental Health Survey (NMHS 2015–16) and the India State-Level Disease Burden Initiative (*The Lancet Psychiatry* / *The Lancet Global Health*) — document both high disorder prevalence (~10.6% current adult mental morbidity; roughly 1 in 7 Indians affected across broader burden assessments) and a severe treatment gap (70–92%, commonly cited around ~83–84.5%), alongside acute shortages of psychiatrists (~0.75 per 100,000 population vs. WHO's commonly cited benchmark of 3 per 100,000) and neurologists (~1 per 500,000–1,000,000 population vs. ~1 per 100,000 benchmark).

For emerging healthcare technology startups building portable, clinician-supervised neuromodulation ecosystems — such as Delhi-based Marbles Health's EASE platform (and global peers such as Flow Neuroscience, BrainsWay, NeuroStar, Soterix Medical, and MagVenture) — winning institutional adoption requires more than hardware innovation. Small startup teams must systematically:
1. Map credible hospitals, specialty psychiatry centres, and neurology departments using verifiable public sources;
2. Separate confirmed institutional facts from unverified assumptions;
3. Prioritize business development (BD) outreach transparently without wasting founder time;
4. Run disciplined, hypothesis-driven messaging experiments to learn what actually earns clinician trust and meeting time.

**NeuroReach AI** operationalizes this workflow as a lightweight, full-stack MVP backed by PostgreSQL/SQLAlchemy, FastAPI, React, Recharts, Pandas, and the official Google Gemini SDK (`google-genai`). This report anchors the software in verified Indian healthcare data, a grounded Hyderabad institutional map, a balanced neuromodulation competitor review, and three structured GTM experiments ready for ethical execution.

---

## 2. Indian Brain Health and Mental Healthcare Landscape

### 2.1 Disease Burden & Prevalence
- **Mental Health Disorders (NMHS 2015–16, NIMHANS / MoHFW):**
  - **Current prevalence (adults 18+):** ~10.6% experience active mental health disorders.
  - **Lifetime prevalence:** ~13.7%.
  - **Urban–rural contrast:** Urban/metropolitan areas exhibit notably higher recorded mental morbidity (~13.5%) compared to rural areas (~6.9%), reflecting stress, migration, fragmentation, and likely higher detection/awareness in metros.
- **Broad Burden (*The Lancet* / India State-Level Disease Burden Initiative):**
  - Roughly **1 in 7 Indians** are affected by mental disorders of varying severity, with depressive and anxiety disorders driving a large share of non-fatal disability (Years Lived with Disability, YLDs), particularly among young adults.
- **Neurological Disorders (ICMR / GBD / *The Lancet Global Health*):**
  - Non-communicable neurological disorders (including stroke, headache disorders, epilepsy, and age-related dementias) represent a rapidly growing share of India's Disability-Adjusted Life Years (DALYs), accelerated by demographic aging and lifestyle transitions.

### 2.2 The Treatment Gap
Per NMHS 2015–16 data reported via MoHFW/PIB and peer-reviewed summaries:
- **Overall treatment gap:** 70%–92% across disorders (commonly summarized around **83%–84.5%**).
- **Selected disorder-specific gaps:**
  - Common Mental Disorders (depression/anxiety): ~85.0%
  - Severe Mental Disorders (psychosis): ~73.6%–75.5%
  - Alcohol Use Disorders: ~86.3%
  - Tobacco Use Disorders: ~91.8%

### 2.3 Specialist Workforce Shortages
- **Psychiatrists:** India is widely cited at **~0.75 psychiatrists per 100,000 population** — roughly four times below the WHO's benchmark of **3 per 100,000** — with severe inter-state maldistribution (e.g., substantially higher density in states like Kerala vs. critically low density in several northern/central states).
- **Neurologists:** Professional bodies (Indian Academy of Neurology / Neurological Society of India) report roughly **1 neurologist per 500,000 to 1,000,000 population** (~2,500–3,800 qualified neurologists nationally across >1.4 billion people), compared against a WHO reference ratio of **1 per 100,000**. Most specialists cluster in major metropolitan hubs.
- **Allied professionals:** Clinical psychologists, psychiatric social workers, and psychiatric nurses face even sharper scarcity relative to population need.

### 2.4 Policy, Digital Infrastructure & Regulatory Context
- **Mental Healthcare Act (MHCA) 2017:** Legally recognizes the right to access mental healthcare, decriminalizes suicide attempts, and mandates Mental Health Review Boards.
- **District Mental Health Programme (DMHP):** Aims to decentralize care to district hospitals and primary health centres under the National Mental Health Programme (NMHP).
- **Tele-MANAS (launched Oct 2022, MoHFW / NIMHANS):** 24/7 toll-free multilingual tele-mental health network (e.g., shortcode 14416) using a three-tier model (Tier 1 counsellors → Tier 2 specialists → Tier 3 in-person DMHP referrals). Recognized by WHO as a scalable LMIC digital health model.
- **NMC Postgraduate Training Guidelines:** The National Medical Commission's competency-based MD Psychiatry curriculum explicitly includes exposure to physical treatment modalities including Modified ECT and non-invasive neuromodulation (e.g., rTMS), creating a gradual training foundation for younger cohorts of Indian psychiatrists.
- **CDSCO Medical Device Rules (MDR) 2017:** Categorizes medical devices into risk classes **A (low), B (low–moderate), C (moderate–high), and D (high)**. Non-invasive therapeutic electrical/magnetic neuromodulation devices generally fall into Class B or C depending on mechanism, invasiveness, and risk profile (requiring appropriate State or Central Licensing Authority approval, ISO 13485 QMS, and clinical/safety compliance). *Exact device classification must always be verified directly on the official CDSCO portal.*

---

## 3. Target Market Segmentation

Rather than treating "healthcare providers" as a single homogeneous segment, institutional BD should differentiate five archetypes:

| Segment | Typical Role & Infrastructure | Potential Hypothesis for Brain Health Tech | Likely Adoption Barrier (To Verify) |
| :--- | :--- | :--- | :--- |
| **Standalone Psychiatry Clinics** | 1–5 psychiatrists, high outpatient volume, faster owner decision-making | Early-adopter channel for compact, lower-CapEx supervised tools | Limited floor space, price sensitivity, out-of-pocket patient willingness |
| **Specialized Mental Health Centres** | Multi-doctor psychiatric hospitals, de-addiction, psychotherapy, often ECT/rTMS | Strongest domain alignment; existing familiarity with non-pharmacological modalities | Must differentiate against existing rTMS/ECT workflows and prove clear utility |
| **Multispecialty Corporate Hospitals** | Dedicated Neurology & Psychiatry CoEs, high brand trust, diagnostic imaging/EEG | Flagship institutional credibility & multi-department referrals | Longer procurement cycles, committee approvals, ROI hurdles |
| **Public / Teaching Institutions** | High patient volume, academic research mandate, MD/DM residents | Potential clinical validation, academic collaborations, and resident training exposure | Tender/public procurement timelines, budget constraints, ethics board approvals |
| **Neuro-Rehabilitation Centres** | Post-stroke, TBI, occupational therapy, physiotherapy | Exploratory adjacent market for cognitive/neuro-rehab protocols | Regulatory/evidence scope may differ from psychiatric indications; requires careful verification |

---

## 4. Geographic Market Mapping: Hyderabad Initial Research Market

Hyderabad was selected as the initial pilot research market because it combines: (a) a major apex government psychiatric teaching institute, (b) premier autonomous medical referral infrastructure, (c) dense corporate multispecialty hospital chains with dedicated Neurosciences and Psychiatry centres, and (d) specialized private psychiatric hospitals.

Below is the **verified, publicly documented starter list** (also exported cleanly in `research/provider_database.csv`). *No unverified phone numbers, personal emails, or invented doctor identities are recorded.*

| # | Institution | Type | Locality (Hyderabad) | Documented Specialties | Official Website / Source | Status | Research Date |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Institute of Mental Health (IMH) | Mental Health Centre | Erragadda | Psychiatry, De-addiction, Teaching/Tertiary | [imhhyd.org](http://imhhyd.org/) | Partially Verified | 2026-12-20 |
| 2 | Nizam's Institute of Medical Sciences (NIMS) | Hospital | Punjagutta | Neurology, Psychiatry, Tertiary Referral | [nims.edu.in](https://www.nims.edu.in) / [MoHFW](https://rarediseases.mohfw.gov.in/) | Partially Verified | 2026-12-20 |
| 3 | Apollo Hospitals (Hyderabad Campuses) | Hospital | Jubilee Hills / Secunderabad / Hyderguda | Neurology, Neurosurgery, Psychiatry, Psychology | [apollohospitals.com](https://www.apollohospitals.com) | Verified | 2026-12-20 |
| 4 | Yashoda Hospitals (Hyderabad Campuses) | Hospital | Somajiguda / Secunderabad / Malakpet / Hitec City | Neurology, Neuro-ICU, Psychiatry, Behavioral Therapy | [yashodahospitals.com](https://www.yashodahospitals.com) | Verified | 2026-12-20 |
| 5 | KIMS Hospitals | Hospital | Secunderabad & Regional | Neurology, DBS, Psychiatry, Behavioral Health | [kimshospitals.com](https://www.kimshospitals.com) | Verified | 2026-12-20 |
| 6 | AIG Hospitals | Hospital | Gachibowli (West Corridor) | Psychiatry (Adult, Geriatric, Child, Addiction), Neurology | [aighospitals.com](https://www.aighospitals.com) | Verified | 2026-12-20 |
| 7 | Asha Hospital | Mental Health Centre | Banjara Hills *(verify exact campus)* | Psychiatry, De-addiction, Psychotherapy, Neuromodulation | [ashahospital.org](https://ashahospital.org/) | Verified | 2026-12-20 |
| 8 | Chetana Hospital | Mental Health Centre | *Verify locality on portal* | Neuropsychiatry, Behavioral Health, De-addiction | [chetanahospital.com](https://www.chetanahospital.com/) | Partially Verified | 2026-12-20 |
| 9 | CARE Hospitals (Hyderabad) | Hospital | *Verify specific branch* | Neurology, Neurosurgery, Psychiatry | [carehospitals.com](https://www.carehospitals.com/) | Verified | 2026-12-20 |
| 10 | Continental Hospitals | Hospital | Gachibowli *(verify exact campus)* | Neurology, Neurosurgery, Psychiatry, Psychology | [continentalhospitals.com](https://continentalhospitals.com/) | Verified | 2026-12-20 |
| 11 | Rainbow Children's Hospital | Hospital | Multiple campuses | Pediatric Neurology, Child Development | [rainbowhospitals.in](https://www.rainbowhospitals.in) | Partially Verified | 2026-12-20 |

*Note:* The 20 records preloaded inside the live **NeuroReach AI** application database are **explicitly synthetic `Illustrative Demo` records** designed to showcase CRUD, filtering, scoring, and charts safely without polluting demo state with unverified operational notes. Real verified records from `research/provider_database.csv` can be imported directly via the UI's **Import CSV** button.

---

## 5. Competitor and Alternative Solution Analysis

A balanced comparison of non-invasive neuromodulation ecosystems — clearly distinguishing verified regulatory milestones from company marketing claims — is summarized below (full matrix in `research/competitor_analysis.csv`):

| Company | Technology | Setting | Key Regulatory Milestones (Publicly Documented) | Publicly Documented Business Model | Key Distinction / Verification Caveat |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Marbles Health (EASE)** | Portable tES/tDCS + 4-ch EEG + Cognitive-Emotional Training (CET) + Clinician Dashboard | In-clinic & clinician-supervised at-home | Reported CDSCO-approved in India; ISO/IEC electrical safety standards cited publicly | Prescription clinician-supervised platform (exact pricing not publicly disclosed) | Verify exact CDSCO license number/class and independent peer-reviewed outcome studies; distinguish press/marketing phrasing ("first", adoption counts) from registry records |
| **Flow Neuroscience (FL-100)** | At-home tDCS headset + behavioral therapy app | At-home (patient-administered) | FDA PMA (`P230024`) for MDD (adults 18+, non-refractory); EU/UK CE Mark Class IIa (since 2019) | D2C purchase/rental + NHS / health-system institutional partnerships | Notable global benchmark combining at-home tDCS with a *Nature Medicine* RCT (EMPOWER trial) and FDA PMA |
| **BrainsWay (Deep TMS)** | Deep TMS (patented H-coils) | In-clinic / hospital outpatient | Multiple FDA De Novo / 510(k) clearances (MDD, OCD, smoking cessation, teen depression, PTSD symptoms, accelerated protocols); CE Mark | Capital sales, leasing, system-use & clinic enablement/reimbursement support | Heavy clinic-grade magnetic hardware; broader cortical reach and extensive reimbursement ecosystem in US |
| **NeuroStar (Neuronetics)** | Traditional figure-8 coil rTMS | In-clinic / office TMS centres | Extensive FDA 510(k) clearances (MDD, anxious depression, adolescent depression, etc.) | Equipment purchase/lease + utilization-based "pay-per-click" fee per session | Pay-per-click lowers upfront CapEx barrier while aligning revenue with clinic volume |
| **Soterix Medical** | Clinical rTMS (SPRY TMS), HD-tDCS, trial-grade tDCS/tACS, neuronavigation | Clinical & academic research | FDA 510(k) clearances (SPRY TMS for MDD, neuronavigation tools); CE-marked lines | Capital hardware & specialized clinical/research accessories | High credibility in academic neuro-research labs and clinical trials |
| **MagVenture** | Clinical & research TMS (incl. Express TMS / Theta Burst Stimulation) | Academic & clinical TMS centres | Global CE/regulatory clearances across clinical markets | Direct sales & distributor-led capital equipment | Well-known for 3-minute Theta Burst protocols; high-CapEx room installation |

### Strategic Takeaway (Hypothesis)
Clinical TMS incumbents (**BrainsWay, NeuroStar, MagVenture**) solve high-acuity, in-office psychiatric care but demand dedicated physical space, trained technicians, and significant capital outlay. By contrast, portable tES/tDCS platforms (**Flow Neuroscience, Marbles Health EASE**) aim to lower space and infrastructure barriers — making **workflow fit, clinician oversight, objective measurement (e.g., EEG/reporting), and trust-building evidence** decisive levers for institutional adoption in India.

---

## 6. Potential Market Opportunities *(Research Hypotheses)*

The following are structured **hypotheses** requiring primary clinician interviews and validation — not confirmed commercial opportunities:

1. **Outpatient Adjunct Workflows at Specialty Mental Health Centres:** High-volume private psychiatric hospitals (such as those already familiar with ECT/rTMS) may be most receptive to evaluating portable, supervised adjunct options for patients seeking non-pharmacological choices or unable to commute frequently for in-clinic sessions.
2. **Tier-1 Metro Hub → Satellite / Supervised Follow-Up:** Because specialists are heavily concentrated in metro cities, clinician-supervised home-continuation models could theoretically expand geographic reach for urban clinics serving patients from surrounding towns.
3. **Academic & Postgraduate Education Collaborations:** Given NMC's competency requirements in non-invasive neuromodulation for MD Psychiatry residents, structured educational workshops or institutional research pilots at teaching hospitals could build early clinician familiarity and local clinical evidence.
4. **Low-Barrier Commercial Structures:** Borrowing from NeuroStar's pay-per-click model and Flow's rental flexibility, reducing upfront hardware CapEx via pay-per-session, subscription, or pilot-to-lease tiers may lower friction for smaller independent Indian clinics.
5. **Multispecialty Neurology Cross-Referrals (Exploratory):** Post-stroke/neuro-rehab departments represent an adjacent research area — strictly contingent on regulatory indication scope and peer-reviewed evidence.

---

## 7. Structured Doctor Acquisition Strategy

A repeatable, founder-friendly 7-step acquisition funnel operationalized inside **NeuroReach AI**:

1. **Target Specialty Selection:** Start narrow — prioritize Psychiatry, Neuropsychiatry, and specialized Mental Health Centres before expanding into Neurology or Neuro-rehabilitation.
2. **Institutional Segmentation:** Separate *Independent Clinics*, *Specialty Mental Health Centres*, *Corporate Multispecialty Hospitals*, and *Teaching Institutions* (different sales cycles and decision-makers).
3. **Transparent Prioritization (Module C):** Score leads with deterministic Python rules (0–100) across specialization (30), services (20), location (15), type/scale (15), verified contact (10), and infrastructure (10). Treat missing fields strictly as `Unknown` rather than negative evidence.
4. **Evidence-Grounded Personalization (Modules B & D):** Generate draft briefings separating verified facts from hypotheses, then draft concise, respectful, claim-free outreach messages across Email, WhatsApp, or LinkedIn.
5. **Ethical Multi-Touch Execution & Logging:** Send manually (no spam automation), log every contact date, next follow-up date, and qualitative objection (cost, evidence, workflow, regulatory, existing TMS/ECT).
6. **Meeting Conversion & Discovery Rubric:** Aim for brief 15-minute discovery conversations focused on understanding clinic workflows, evaluation committees, and evidence thresholds.
7. **Cohort Conversion Analysis (Module E):** Track response rate, positive response rate, and meeting conversion rate per variant; iterate weekly on the single biggest funnel bottleneck.

---

## 8. Proposed GTM Experiments

*(Full operational protocol available in [research/gtm_experiment_plan.md](research/gtm_experiment_plan.md).)*

1. **Experiment 1 — Technology-Focused vs. Clinical Workflow-Focused Outreach:**
   - *Hypothesis:* Workflow-focused framing outperforms hardware/technology framing on Positive Response Rate.
   - *Independent variable:* Message opening angle (Email, controlled send window & CTA).
   - *Target:* Verified Psychiatry department leads & clinic directors in Hyderabad (n ≈ 30/variant initial directional cohort).
   - *Success criteria:* ≥ +5 pp Positive Response Rate or ≥ 2× meetings scheduled without elevated opt-outs.
2. **Experiment 2 — Email-Only vs. Email + Polite Phone Follow-Up:**
   - *Hypothesis:* Adding a respectful Day 3 admin-desk follow-up call improves reach at hospitals with only general public contacts.
   - *Independent variable:* Channel sequence (Email-only vs. Email + Phone verification).
   - *Metrics:* Right-Person Contact Rate, Response Rate, Meeting Conversion Rate, Intern Minutes per Meeting.
   - *Success criteria:* ≥ 2× Meeting Conversion Rate within ≤ 90 minutes effort per meeting.
3. **Experiment 3 — "Workflow Research Session" vs. "Product Demo / Pilot Pitch":**
   - *Hypothesis:* Low-pressure discovery framing yields more initial meetings than a demo pitch; *guardrail metric:* post-meeting qualification rate.
   - *Independent variable:* Stated purpose / CTA value proposition (WhatsApp/LinkedIn).
   - *Success criteria:* ≥ +4 pp Meeting Conversion Rate while retaining ≥ 40% post-meeting qualification.

---

## 9. Findings and Recommendations

1. **Lead with workflow, not specs:** Clinician scarcity in India creates extreme time pressure; outreach should respect doctors' time, avoid hype, and inquire about workflow fit rather than listing hardware specs upfront.
2. **Verify before automating:** Unverified contact lists burn startup credibility quickly. NeuroReach AI enforces explicit `Verified` / `Partially Verified` / `Unverified` / `Illustrative Demo` states and flags missing info clearly.
3. **Target specialized mental health centres early:** Hypothesis — standalone psychiatric hospitals and multi-doctor clinics have stronger domain alignment and shorter decision cycles than massive corporate hospital committees, making them ideal early pilot targets alongside 1–2 flagship academic/tertiary validation conversations.
4. **Invest in local evidence & regulatory transparency:** Competing alongside FDA-cleared global benchmarks (Flow PMA, BrainsWay/NeuroStar 510(k)s) means Indian clinicians will naturally ask for exact CDSCO license documentation, safety standards, and peer-reviewed clinical outcomes.
5. **Measure learning, not vanity sends:** Track *positive* response rates, *meeting conversion*, and *qualitative objections* separately so small cohorts produce real operational insight rather than misleading averages.

---

## 10. Limitations

- **Secondary data only:** All findings rely on publicly accessible reports, government releases, and institutional websites accessed on December 20, 2026 — no primary clinician interviews or field surveys were conducted.
- **Survey vintage:** India's most comprehensive national psychiatric baseline remains the **NMHS 2015–16**; post-pandemic shifts and newer urban trends may exceed those baseline estimates.
- **Incomplete institutional granularity:** Specific campus addresses, named department heads, device inventories (e.g., whether a hospital already operates rTMS/ECT), and direct professional contacts were intentionally left blank/`Unknown` where not publicly verifiable.
- **Commercial opacity:** Exact pricing, reimbursement terms, and adoption figures for private neuromodulation companies are rarely audited publicly; company marketing statements must be treated cautiously.
- **No statistical power in simulated app data:** Built-in experiment numbers in the web app are illustrative placeholders only; even real early startup cohorts (n = 25–50/variant) should be interpreted directionally, not as statistically definitive A/B proofs.

---

## 11. References

*(All sources accessed December 20, 2026. Search redirect links resolved to canonical public domains listed below.)*

1. **Press Information Bureau (PIB) / Ministry of Health and Family Welfare (MoHFW), Government of India** — National Mental Health Survey (NMHS 2015–16) prevalence, treatment gap, and mental health initiatives. https://pib.gov.in
2. **MoHFW, Government of India — Tele-MANAS & Mental Health Programs** — Tiered national tele-mental health infrastructure and National Mental Health Programme. https://mohfw.gov.in
3. **India State-Level Disease Burden Initiative (*The Lancet Psychiatry* / *The Lancet Global Health* / ICMR / IHME via PubMed Central)** — Mental and neurological disorder burden in India (DALYs, YLDs). https://www.ncbi.nlm.nih.gov/pmc/ · https://icmr.gov.in · https://www.healthdata.org
4. **National Medical Commission (NMC)** — Competency-based MD Psychiatry postgraduate training curriculum (including ECT & non-invasive neuromodulation competencies) and PG seat matrix. https://www.nmc.org.in
5. **Indian Academy of Neurology / World Neurology Online / *The Hindu*** — Estimates of India's neurologist count and population ratio relative to WHO benchmark. https://www.thehindu.com · https://worldneurologyonline.com
6. **Marbles Health** — Official product information on EASE (tES/tDCS, 4-ch EEG, CET, clinician dashboard) and public press coverage (*BioSpectrum India*, *Forbes*). https://www.marbles.health · https://www.biospectrumindia.com · https://www.forbes.com
7. **U.S. Food and Drug Administration (FDA)** — Public PMA / De Novo / 510(k) device records for Flow Neuroscience FL-100 (`P230024`), BrainsWay Deep TMS, NeuroStar (Neuronetics), and Soterix Medical. https://www.fda.gov
8. **Flow Neuroscience / ClinicalTrials.gov** — FL-100 CE Mark, NHS Innovation Accelerator context, and EMPOWER clinical trial. https://www.flowneuroscience.com · https://clinicaltrials.gov
9. **BrainsWay / Soterix Medical / MagVenture** — Public clinical neuromodulation product and regulatory documentation. https://www.brainsway.com · https://www.soterixmedical.com · https://www.magventure.com
10. **Verified Hyderabad Institutional Portals:**
    - Institute of Mental Health, Erragadda: http://imhhyd.org/
    - Nizam's Institute of Medical Sciences (NIMS): https://www.nims.edu.in
    - Apollo Hospitals: https://www.apollohospitals.com
    - Yashoda Hospitals: https://www.yashodahospitals.com
    - KIMS Hospitals: https://www.kimshospitals.com
    - AIG Hospitals: https://www.aighospitals.com
    - Asha Hospital: https://ashahospital.org/
    - Chetana Hospital: https://www.chetanahospital.com/
    - CARE Hospitals: https://www.carehospitals.com/
    - Continental Hospitals: https://continentalhospitals.com/
    - Rainbow Children's Hospital: https://www.rainbowhospitals.in
