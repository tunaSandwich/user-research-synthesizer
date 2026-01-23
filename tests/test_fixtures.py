"""Test file to verify pytest fixtures are working correctly."""
import pytest
from pathlib import Path


def test_sample_fathom_payload(sample_fathom_payload):
    """Verify sample_fathom_payload fixture provides correct structure."""
    assert "title" in sample_fathom_payload
    assert "[goodpods-pro]" in sample_fathom_payload["title"]
    assert "created_at" in sample_fathom_payload
    assert "transcript" in sample_fathom_payload
    assert len(sample_fathom_payload["transcript"]) == 4
    assert sample_fathom_payload["calendar_invitees"][0]["is_external"] is True


def test_sample_fathom_payload_minimal(sample_fathom_payload_minimal):
    """Verify minimal payload fixture handles empty fields."""
    assert "title" in sample_fathom_payload_minimal
    assert len(sample_fathom_payload_minimal["transcript"]) == 0
    assert "recorded_by" not in sample_fathom_payload_minimal


def test_sample_fathom_payload_no_prefix(sample_fathom_payload_no_prefix):
    """Verify no-prefix payload doesn't have initiative bracket."""
    assert "[" not in sample_fathom_payload_no_prefix["title"]
    assert "General Interview" in sample_fathom_payload_no_prefix["title"]
    assert len(sample_fathom_payload_no_prefix["action_items"]) > 0


def test_mock_claude(mock_claude):
    """Verify mock_claude fixture returns expected content."""
    insights = mock_claude.extract_interview_insights.return_value
    assert "Interview Insights" in insights
    assert "Notable Quotes" in insights
    
    report = mock_claude.synthesize_report.return_value
    assert "# Test Initiative Report" in report
    assert "Key Themes" in report
    assert "Interview Log" in report


def test_tmp_data_dir(tmp_data_dir):
    """Verify tmp_data_dir creates proper directory structure."""
    assert tmp_data_dir.exists()
    assert (tmp_data_dir / "data").exists()
    assert (tmp_data_dir / "outputs").exists()


def test_tmp_data_dir_with_surveys(tmp_data_dir_with_surveys):
    """Verify survey data is created in temp directory."""
    data_dir = tmp_data_dir_with_surveys / "data"
    
    survey_file = data_dir / "survey_q4.csv"
    assert survey_file.exists()
    content = survey_file.read_text()
    assert "Feature Request" in content
    assert "NPS Score" in content
    
    notes_file = data_dir / "researcher_notes.md"
    assert notes_file.exists()
    assert "Researcher Notes" in notes_file.read_text()


def test_client_fixture(client):
    """Verify FastAPI test client is properly configured."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "research-synthesizer"}


def test_mock_initiatives_config(mock_initiatives_config):
    """Verify initiatives configuration fixture."""
    assert "goodpods-pro" in mock_initiatives_config["initiatives"]
    assert mock_initiatives_config["default_initiative"] == "general"
    assert len(mock_initiatives_config["initiatives"]) == 3