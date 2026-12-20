import io
from typing import Dict, List, Tuple
import pandas as pd
from app.schemas import PROVIDER_TYPES, VERIFICATION_STATUSES

CSV_COLUMNS = [
    "provider_name",
    "provider_type",
    "city",
    "locality",
    "specializations",
    "website",
    "contact_details",
    "source_url",
    "verification_status",
    "research_notes",
    "is_demo",
]


def export_providers_to_csv(providers: List) -> str:
    rows = []
    for p in providers:
        rows.append(
            {
                "provider_name": p.provider_name,
                "provider_type": p.provider_type,
                "city": p.city,
                "locality": p.locality or "Unknown",
                "specializations": p.specializations,
                "website": p.website or "",
                "contact_details": p.contact_details or "",
                "source_url": p.source_url or "",
                "verification_status": p.verification_status,
                "research_notes": p.research_notes or "",
                "is_demo": bool(p.is_demo),
            }
        )
    df = pd.DataFrame(rows, columns=CSV_COLUMNS)
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    return buffer.getvalue()


def parse_providers_csv(file_bytes: bytes) -> Tuple[List[Dict], List[str]]:
    """
    Parse and validate uploaded CSV bytes using Pandas.
    Accepts flexible column header casing and normalizes values safely.
    """
    try:
        df = pd.read_csv(io.BytesIO(file_bytes), dtype=str).fillna("")
    except Exception as exc:
        return [], [f"Could not parse CSV file: {exc}"]

    # Normalize column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    # Common alias mapping
    aliases = {
        "name": "provider_name",
        "type": "provider_type",
        "specialty": "specializations",
        "specialties": "specializations",
        "contact": "contact_details",
        "notes": "research_notes",
        "status": "verification_status",
    }
    df = df.rename(columns={k: v for k, v in aliases.items() if k in df.columns and v not in df.columns})

    required = ["provider_name", "city", "specializations"]
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        return [], [f"Missing required CSV column(s): {', '.join(missing_cols)}"]

    valid_records: List[Dict] = []
    errors: List[str] = []

    for idx, row in df.iterrows():
        line_no = idx + 2
        name = str(row.get("provider_name", "")).strip()
        city = str(row.get("city", "")).strip()
        specs = str(row.get("specializations", "")).strip()
        if not name or not city or not specs:
            errors.append(f"Row {line_no}: provider_name, city, and specializations are required.")
            continue

        ptype = str(row.get("provider_type", "Other")).strip() or "Other"
        if ptype not in PROVIDER_TYPES:
            matched = next((t for t in PROVIDER_TYPES if t.lower() == ptype.lower()), None)
            ptype = matched if matched else "Other"

        vstatus = str(row.get("verification_status", "Unverified")).strip() or "Unverified"
        if vstatus not in VERIFICATION_STATUSES:
            matched_v = next((v for v in VERIFICATION_STATUSES if v.lower() == vstatus.lower()), None)
            vstatus = matched_v if matched_v else "Unverified"

        is_demo_raw = str(row.get("is_demo", "")).strip().lower()
        is_demo = is_demo_raw in ("true", "1", "yes") or vstatus == "Illustrative Demo"

        valid_records.append(
            {
                "provider_name": name,
                "provider_type": ptype,
                "city": city,
                "locality": str(row.get("locality", "")).strip() or "Unknown",
                "specializations": specs,
                "website": str(row.get("website", "")).strip() or None,
                "contact_details": str(row.get("contact_details", "")).strip() or None,
                "source_url": str(row.get("source_url", "")).strip() or None,
                "verification_status": vstatus,
                "research_notes": str(row.get("research_notes", "")).strip(),
                "is_demo": is_demo,
            }
        )

    return valid_records, errors
