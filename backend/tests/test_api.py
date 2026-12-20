"""
NeuroReach AI — Automated Backend API Tests
Covers all 12 testing requirements using an isolated temporary SQLite database.
"""

import io
import os
import sys
import pytest
from fastapi.testclient import TestClient

# Force isolated test DB and disable real API calls / seed
os.environ["DATABASE_URL"] = "sqlite:///./test_neuroreach.db"
os.environ["GEMINI_API_KEY"] = ""
os.environ["SEED_DEMO_DATA"] = "false"

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import Base, engine, SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.services.scoring import calculate_lead_score  # noqa: E402
from app.schemas import ScoringInputs  # noqa: E402


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_db_file():
    yield
    engine.dispose()
    test_file = os.path.abspath("test_neuroreach.db")
    if os.path.exists(test_file):
        os.remove(test_file)


@pytest.fixture
def client():
    return TestClient(app)


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["gemini"]["mode"] == "offline_fallback"


def test_provider_crud_search_and_filter(client):
    # 1. Create
    payload = {
        "provider_name": "Test Neuro Clinic",
        "provider_type": "Clinic",
        "city": "Hyderabad",
        "locality": "Test Area",
        "specializations": "Neurology, Psychiatry",
        "verification_status": "Unverified",
        "research_notes": "Unit test record",
        "is_demo": True,
    }
    created = client.post("/api/providers", json=payload)
    assert created.status_code == 201
    pid = created.json()["id"]

    # Create second provider in another city
    client.post(
        "/api/providers",
        json={
            "provider_name": "Other City Hospital",
            "provider_type": "Hospital",
            "city": "Mumbai",
            "specializations": "General Medicine",
            "verification_status": "Unverified",
            "is_demo": True,
        },
    )

    # 2. Search & Filter
    assert len(client.get("/api/providers?search=Test Neuro").json()) == 1
    assert len(client.get("/api/providers?city=Hyderabad").json()) == 1
    assert len(client.get("/api/providers?provider_type=Hospital").json()) == 1
    assert len(client.get("/api/providers?specialty=Psychiatry").json()) == 1

    # 3. Edit
    upd = client.put(f"/api/providers/{pid}", json={"locality": "Updated Area"})
    assert upd.status_code == 200
    assert upd.json()["locality"] == "Updated Area"

    # 4. Delete
    dele = client.delete(f"/api/providers/{pid}")
    assert dele.status_code == 200
    assert client.get(f"/api/providers/{pid}").status_code == 404


def test_csv_import_and_export(client):
    csv_data = (
        "provider_name,provider_type,city,locality,specializations,verification_status,is_demo\n"
        "CSV Provider Alpha,Hospital,Hyderabad,Zone A,Psychiatry,Illustrative Demo,true\n"
        "CSV Provider Beta,Mental Health Centre,Bengaluru,Zone B,Clinical Psychology,Unverified,false\n"
    )
    imp = client.post(
        "/api/providers/import/csv",
        files={"file": ("providers.csv", io.BytesIO(csv_data.encode("utf-8")), "text/csv")},
    )
    assert imp.status_code == 200
    assert imp.json()["imported_count"] == 2
    assert imp.json()["skipped_count"] == 0

    exp = client.get("/api/providers/export/csv?city=Hyderabad")
    assert exp.status_code == 200
    text = exp.text
    assert "CSV Provider Alpha" in text
    assert "CSV Provider Beta" not in text


def test_ai_research_and_gemini_fallback(client):
    p = client.post(
        "/api/providers",
        json={
            "provider_name": "Fallback Research Hospital",
            "provider_type": "Hospital",
            "city": "Hyderabad",
            "specializations": "Psychiatry, Neurology",
            "verification_status": "Illustrative Demo",
            "is_demo": True,
        },
    ).json()

    res = client.post(f"/api/research/analyze/{p['id']}")
    assert res.status_code == 201
    report = res.json()
    assert report["model_used"] == "fallback-deterministic"
    assert report["is_ai_generated"] is False
    assert "provider_overview" in report
    assert len(report["missing_information"]) > 0
    assert len(report["verified_facts"]) > 0
    assert len(report["assumptions_and_hypotheses"]) > 0

    # Saved & retrievable
    listed = client.get(f"/api/research?provider_id={p['id']}").json()
    assert len(listed) == 1


def test_lead_scoring_and_missing_data_neutrality():
    # Max score = 100
    full_inputs = ScoringInputs(
        relevant_specialization="primary",
        relevant_services="strong",
        location_suitability="priority_city",
        provider_type_scale="hospital_or_multi_dept",
        verified_contact="verified_department_or_dm",
        relevant_infrastructure="documented",
    )
    score, cat, breakdown, missing, _ = calculate_lead_score(full_inputs)
    assert score == 100.0
    assert cat == "High Priority"
    assert len(missing) == 0

    # Unknown inputs tracked separately as missing info
    partial = ScoringInputs(
        relevant_specialization="primary",  # 30
        relevant_services="unknown",
        location_suitability="priority_city",  # 15
        provider_type_scale="unknown",
        verified_contact="unknown",
        relevant_infrastructure="unknown",
    )
    score2, cat2, breakdown2, missing2, expl2 = calculate_lead_score(partial)
    assert score2 == 45.0
    assert cat2 == "Medium Priority"
    assert len(missing2) == 4
    assert breakdown2["relevant_services"]["assessed"] is False
    assert "not penalized" in expl2.lower()


def test_lead_crud_status_and_explain(client):
    p = client.post(
        "/api/providers",
        json={
            "provider_name": "CRM Test Hospital",
            "provider_type": "Hospital",
            "city": "Hyderabad",
            "specializations": "Psychiatry",
            "is_demo": True,
        },
    ).json()

    lead = client.post(
        "/api/leads",
        json={
            "provider_id": p["id"],
            "lead_status": "New",
            "scoring_inputs": {
                "relevant_specialization": "primary",
                "relevant_services": "strong",
                "location_suitability": "priority_city",
                "provider_type_scale": "hospital_or_multi_dept",
                "verified_contact": "general_only",
                "relevant_infrastructure": "unknown",
            },
        },
    )
    assert lead.status_code == 201
    lid = lead.json()["id"]
    assert lead.json()["priority_score"] == 85.0
    assert lead.json()["priority_category"] == "High Priority"

    # Update status
    upd = client.put(f"/api/leads/{lid}", json={"lead_status": "Contacted", "assigned_notes": "Sent intro email"})
    assert upd.status_code == 200
    assert upd.json()["lead_status"] == "Contacted"

    # Narrative explanation must NOT change numeric score
    explained = client.post(f"/api/leads/{lid}/explain")
    assert explained.status_code == 200
    assert explained.json()["priority_score"] == 85.0
    assert explained.json()["ai_explanation"] is not None


def test_outreach_generate_and_save(client):
    gen = client.post(
        "/api/outreach/generate",
        json={
            "recipient_name": "Dr. Placeholder",
            "provider_name": "Test Clinic",
            "specialty": "Psychiatry",
            "channel": "Email",
            "purpose": "Exploratory conversation about outpatient workflow research",
            "verified_context": "Listed Psychiatry specialization.",
        },
    )
    assert gen.status_code == 200
    draft = gen.json()
    assert draft["subject_line"]
    assert "Test Clinic" in draft["message_body"]

    saved = client.post(
        "/api/outreach",
        json={
            "recipient_name": "Dr. Placeholder",
            "provider_name": "Test Clinic",
            "specialty": "Psychiatry",
            "channel": "Email",
            "purpose": "Exploratory conversation",
            "subject_line": draft["subject_line"],
            "message_body": draft["message_body"],
            "status": "Draft",
            "is_demo": True,
        },
    )
    assert saved.status_code == 201
    assert len(client.get("/api/outreach").json()) == 1


def test_experiment_rates_validation_and_dashboard_metrics(client):
    exp = client.post(
        "/api/experiments",
        json={
            "name": "Rate Math Test",
            "hypothesis": "Workflow messaging gets more replies.",
            "target_audience": "Psychiatry leads",
            "channel": "Email",
            "status": "Active",
            "is_demo": True,
            "variants": [
                {
                    "variant_label": "Variant A",
                    "variant_description": "Tech focus",
                    "messages_sent": 40,
                    "responses": 4,
                    "positive_responses": 2,
                    "meetings_scheduled": 1,
                },
                {
                    "variant_label": "Variant B",
                    "variant_description": "Workflow focus",
                    "messages_sent": 40,
                    "responses": 10,
                    "positive_responses": 6,
                    "meetings_scheduled": 4,
                },
            ],
        },
    )
    assert exp.status_code == 201
    data = exp.json()
    var_a, var_b = data["results"]
    assert var_a["response_rate"] == 10.0
    assert var_a["positive_response_rate"] == 5.0
    assert var_a["meeting_conversion_rate"] == 2.5
    assert var_b["response_rate"] == 25.0
    assert var_b["positive_response_rate"] == 15.0
    assert var_b["meeting_conversion_rate"] == 10.0

    # Validation check: responses > messages_sent rejected
    bad = client.post(
        f"/api/experiments/{data['id']}/results",
        json={
            "variant_label": "Bad",
            "variant_description": "Invalid counts",
            "messages_sent": 10,
            "responses": 15,
            "positive_responses": 1,
            "meetings_scheduled": 0,
        },
    )
    assert bad.status_code == 422

    # Analyze endpoint
    analyzed = client.post(f"/api/experiments/{data['id']}/analyze")
    assert analyzed.status_code == 200
    assert "Variant B" in analyzed.json()["ai_analysis"]["observed_winner"]

    # Dashboard computes strictly from DB
    dash = client.get("/api/dashboard/summary").json()
    assert dash["metrics"]["total_messages_sent"] == 80
    assert dash["metrics"]["total_responses"] == 14
    assert dash["metrics"]["positive_responses"] == 8
    assert dash["metrics"]["meetings_scheduled"] == 5
    assert dash["metrics"]["overall_response_rate"] == 17.5
    assert dash["has_demo_data"] is True
