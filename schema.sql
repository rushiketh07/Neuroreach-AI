-- =============================================================================
-- NeuroReach AI — PostgreSQL Database Schema
-- =============================================================================
-- Purpose: Healthcare market intelligence & doctor acquisition MVP schema.
-- Note: Designed for PostgreSQL 14+. Run via:
--   psql -U postgres -d neuroreach -f schema.sql
-- =============================================================================

CREATE TABLE IF NOT EXISTS providers (
    id                  SERIAL PRIMARY KEY,
    provider_name       VARCHAR(255) NOT NULL,
    provider_type       VARCHAR(50) NOT NULL CHECK (
                            provider_type IN ('Hospital', 'Clinic', 'Mental Health Centre', 'Other')
                        ),
    city                VARCHAR(100) NOT NULL,
    locality            VARCHAR(150) DEFAULT 'Unknown',
    specializations     TEXT NOT NULL DEFAULT 'Unknown',
    website             VARCHAR(500) DEFAULT NULL,
    contact_details     TEXT DEFAULT NULL,
    source_url          VARCHAR(500) DEFAULT NULL,
    verification_status VARCHAR(50) NOT NULL DEFAULT 'Unverified' CHECK (
                            verification_status IN ('Verified', 'Partially Verified', 'Unverified', 'Illustrative Demo')
                        ),
    research_notes      TEXT DEFAULT '',
    is_demo             BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_providers_city ON providers(city);
CREATE INDEX IF NOT EXISTS idx_providers_type ON providers(provider_type);
CREATE INDEX IF NOT EXISTS idx_providers_name ON providers(provider_name);
CREATE INDEX IF NOT EXISTS idx_providers_is_demo ON providers(is_demo);

CREATE TABLE IF NOT EXISTS doctors (
    id                  SERIAL PRIMARY KEY,
    provider_id         INTEGER REFERENCES providers(id) ON DELETE SET NULL,
    full_name           VARCHAR(255) NOT NULL,
    role_title          VARCHAR(150) DEFAULT 'Unknown',
    specialty           VARCHAR(150) DEFAULT 'Unknown',
    public_contact      TEXT DEFAULT NULL,
    source_url          VARCHAR(500) DEFAULT NULL,
    verification_status VARCHAR(50) NOT NULL DEFAULT 'Unverified' CHECK (
                            verification_status IN ('Verified', 'Partially Verified', 'Unverified', 'Illustrative Demo')
                        ),
    notes               TEXT DEFAULT '',
    is_demo             BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_doctors_provider ON doctors(provider_id);

CREATE TABLE IF NOT EXISTS provider_research (
    id                          SERIAL PRIMARY KEY,
    provider_id                 INTEGER NOT NULL REFERENCES providers(id) ON DELETE CASCADE,
    research_date               TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    model_used                  VARCHAR(100) NOT NULL DEFAULT 'fallback-deterministic',
    is_ai_generated             BOOLEAN NOT NULL DEFAULT FALSE,
    provider_overview           TEXT NOT NULL,
    identified_specializations  JSONB NOT NULL DEFAULT '[]'::jsonb,
    relevant_departments        JSONB NOT NULL DEFAULT '[]'::jsonb,
    brain_health_relevance      TEXT NOT NULL,
    partnership_considerations  TEXT NOT NULL,
    missing_information         JSONB NOT NULL DEFAULT '[]'::jsonb,
    suggested_next_steps        JSONB NOT NULL DEFAULT '[]'::jsonb,
    verified_facts              JSONB NOT NULL DEFAULT '[]'::jsonb,
    assumptions_and_hypotheses  JSONB NOT NULL DEFAULT '[]'::jsonb,
    raw_json                    JSONB NOT NULL DEFAULT '{}'::jsonb,
    disclaimer                  TEXT NOT NULL DEFAULT 'Experimental research summary based strictly on supplied record fields. Not a clinical recommendation or EASE suitability determination.',
    is_demo                     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_provider_research_provider ON provider_research(provider_id);
CREATE INDEX IF NOT EXISTS idx_provider_research_date ON provider_research(research_date DESC);

CREATE TABLE IF NOT EXISTS leads (
    id                      SERIAL PRIMARY KEY,
    provider_id             INTEGER NOT NULL REFERENCES providers(id) ON DELETE CASCADE,
    doctor_id               INTEGER REFERENCES doctors(id) ON DELETE SET NULL,
    lead_status             VARCHAR(50) NOT NULL DEFAULT 'New' CHECK (
                                lead_status IN (
                                    'New',
                                    'Researching',
                                    'Qualified',
                                    'Contacted',
                                    'Interested',
                                    'Meeting Scheduled',
                                    'Partnership Discussion',
                                    'Closed',
                                    'Not Interested'
                                )
                            ),
    priority_score          NUMERIC(5,2) NOT NULL DEFAULT 0.00 CHECK (priority_score >= 0 AND priority_score <= 100),
    priority_category       VARCHAR(30) NOT NULL DEFAULT 'Low Priority',
    scoring_inputs          JSONB NOT NULL DEFAULT '{}'::jsonb,
    score_breakdown         JSONB NOT NULL DEFAULT '{}'::jsonb,
    missing_info            JSONB NOT NULL DEFAULT '[]'::jsonb,
    score_explanation       TEXT NOT NULL DEFAULT '',
    ai_explanation          TEXT DEFAULT NULL,
    assigned_notes          TEXT DEFAULT '',
    last_contact_date       DATE DEFAULT NULL,
    next_follow_up_date     DATE DEFAULT NULL,
    is_demo                 BOOLEAN NOT NULL DEFAULT FALSE,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_leads_provider ON leads(provider_id);
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(lead_status);
CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(priority_score DESC);

CREATE TABLE IF NOT EXISTS outreach (
    id                      SERIAL PRIMARY KEY,
    provider_id             INTEGER REFERENCES providers(id) ON DELETE SET NULL,
    lead_id                 INTEGER REFERENCES leads(id) ON DELETE SET NULL,
    doctor_id               INTEGER REFERENCES doctors(id) ON DELETE SET NULL,
    recipient_name          VARCHAR(255) NOT NULL DEFAULT 'Unknown',
    provider_name           VARCHAR(255) NOT NULL,
    specialty               VARCHAR(150) DEFAULT 'Unknown',
    channel                 VARCHAR(30) NOT NULL CHECK (channel IN ('Email', 'WhatsApp', 'LinkedIn')),
    purpose                 TEXT NOT NULL,
    verified_context        TEXT DEFAULT '',
    subject_line            VARCHAR(255) DEFAULT NULL,
    message_body            TEXT NOT NULL,
    status                  VARCHAR(40) NOT NULL DEFAULT 'Draft' CHECK (
                                status IN ('Draft', 'Ready', 'Sent (Logged)', 'Replied', 'Archived')
                            ),
    model_used              VARCHAR(100) NOT NULL DEFAULT 'fallback-template',
    is_ai_generated         BOOLEAN NOT NULL DEFAULT FALSE,
    is_demo                 BOOLEAN NOT NULL DEFAULT FALSE,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_outreach_lead ON outreach(lead_id);
CREATE INDEX IF NOT EXISTS idx_outreach_channel ON outreach(channel);
CREATE INDEX IF NOT EXISTS idx_outreach_created ON outreach(created_at DESC);

CREATE TABLE IF NOT EXISTS experiments (
    id                  SERIAL PRIMARY KEY,
    name                VARCHAR(255) NOT NULL,
    hypothesis          TEXT NOT NULL,
    target_audience     VARCHAR(255) NOT NULL,
    channel             VARCHAR(50) NOT NULL,
    status              VARCHAR(40) NOT NULL DEFAULT 'Planned' CHECK (
                            status IN ('Planned', 'Active', 'Completed', 'Paused')
                        ),
    start_date          DATE DEFAULT NULL,
    end_date            DATE DEFAULT NULL,
    notes               TEXT DEFAULT '',
    ai_analysis         JSONB DEFAULT NULL,
    ai_analysis_date    TIMESTAMPTZ DEFAULT NULL,
    is_demo             BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS experiment_results (
    id                      SERIAL PRIMARY KEY,
    experiment_id           INTEGER NOT NULL REFERENCES experiments(id) ON DELETE CASCADE,
    variant_label           VARCHAR(100) NOT NULL,
    variant_description     TEXT NOT NULL,
    messages_sent           INTEGER NOT NULL DEFAULT 0 CHECK (messages_sent >= 0),
    responses               INTEGER NOT NULL DEFAULT 0 CHECK (responses >= 0),
    positive_responses      INTEGER NOT NULL DEFAULT 0 CHECK (positive_responses >= 0),
    meetings_scheduled      INTEGER NOT NULL DEFAULT 0 CHECK (meetings_scheduled >= 0),
    recorded_date           DATE NOT NULL DEFAULT CURRENT_DATE,
    notes                   TEXT DEFAULT '',
    is_demo                 BOOLEAN NOT NULL DEFAULT FALSE,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_responses_le_sent CHECK (responses <= messages_sent),
    CONSTRAINT chk_positive_le_sent CHECK (positive_responses <= messages_sent),
    CONSTRAINT chk_positive_le_responses CHECK (positive_responses <= responses),
    CONSTRAINT chk_meetings_le_sent CHECK (meetings_scheduled <= messages_sent)
);

CREATE INDEX IF NOT EXISTS idx_experiment_results_exp ON experiment_results(experiment_id);
