"""ERP-117: a client-supplied filename is a label, never a path. Needs no database or Redis."""

import io
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user
from app.auth.schemas import CurrentUser
from app.ingestion import jobs
from app.main import app


@pytest.fixture
def accepted(monkeypatch, tmp_path):
    """Upload as a stub user and capture what would be handed to the ingestion job."""
    upload_dir = tmp_path / "a" / "b"
    upload_dir.mkdir(parents=True)
    monkeypatch.setattr("app.ingestion.router.tempfile.mkdtemp", lambda: str(upload_dir))
    captured: dict[str, object] = {}

    def _create_job(owner_id, pdf_path, filename, max_active):
        captured.update(pdf_path=Path(pdf_path), filename=filename)
        return "job-1"

    monkeypatch.setattr(jobs, "try_create_job", _create_job)
    monkeypatch.setattr(jobs, "run_ingestion_job", lambda *args: None)
    app.dependency_overrides[get_current_user] = lambda: CurrentUser(id=uuid.uuid4(), role="user")
    captured["upload_dir"] = upload_dir
    captured["root"] = tmp_path
    try:
        yield captured
    finally:
        app.dependency_overrides.pop(get_current_user, None)


@pytest.mark.parametrize(
    ("sent", "shown"),
    [("../../escape.pdf", "escape.pdf"), ("..", "upload.pdf"), ("a" * 400 + ".pdf", "a" * 196 + ".pdf")],
)
def test_upload_never_builds_a_path_from_the_filename(accepted, sent, shown):
    response = TestClient(app).post(
        "/ingestion/pdf", files={"file": (sent, io.BytesIO(b"%PDF-1.4 test"), "application/pdf")}
    )

    assert response.status_code == 202
    assert accepted["pdf_path"] == accepted["upload_dir"] / "upload.pdf"
    assert accepted["filename"] == shown
    written = [path for path in accepted["root"].rglob("*") if path.is_file()]
    assert written == [accepted["upload_dir"] / "upload.pdf"]
