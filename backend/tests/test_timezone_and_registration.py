from datetime import timezone
from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy.dialects import postgresql

from app.main import app
from app.models.ai_analysis import AIAnalysis
from app.models.authority_note import AuthorityNote
from app.models.report import Report
from app.models.report_status_history import ReportStatusHistory
from app.models.user import User


def test_all_model_datetime_columns_are_timezone_aware():
    """Every DateTime column must use timezone=True and compile to TIMESTAMPTZ on PostgreSQL."""
    expected_columns = [
        (User, "created_at"),
        (User, "updated_at"),
        (Report, "created_at"),
        (Report, "updated_at"),
        (Report, "resolved_at"),
        (AIAnalysis, "created_at"),
        (AuthorityNote, "created_at"),
        (ReportStatusHistory, "created_at"),
    ]
    pg_dialect = postgresql.dialect()
    for model, col_name in expected_columns:
        col = model.__table__.c[col_name]
        assert col.type.timezone is True, f"{model.__tablename__}.{col_name} must have timezone=True"
        compiled = col.type.compile(dialect=pg_dialect)
        assert "WITH TIME ZONE" in compiled.upper(), (
            f"{model.__tablename__}.{col_name} compiled to {compiled}, expected WITH TIME ZONE"
        )


def test_registration_flow_succeeds_with_utc_timestamps():
    """Registering a new user succeeds and returns a valid token and user object."""
    unique_email = f"tz-test-{uuid4().hex[:10]}@example.com"
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/register",
            json={
                "email": unique_email,
                "full_name": "Timezone Test User",
                "password": "StrongPassword123!",
                "role": "citizen",
            },
        )
    assert response.status_code == 201, response.text
    payload = response.json()
    assert "access_token" in payload
    assert payload["user"]["email"] == unique_email
    assert "created_at" in payload["user"]
