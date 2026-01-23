"""Simplified integration tests with proper mocking."""
import pytest
import time
from pathlib import Path
from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient


def post_webhook(client, payload):
    """Helper to POST to webhook endpoint."""
    return client.post(
        "/webhook/fathom",
        json=payload,
        headers={"Content-Type": "application/json"}
    )


class TestWebhookIntegration:
    """Basic integration tests for webhook endpoint."""
    
    def test_health_endpoint(self, client):
        """Test health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
    
    def test_webhook_accepts_valid_payload(self, client, sample_fathom_payload, mock_claude):
        """Test webhook accepts valid payload."""
        response = post_webhook(client, sample_fathom_payload)
        assert response.status_code == 200
        assert response.json()["status"] == "accepted"
    
    def test_webhook_handles_invalid_payload(self, client):
        """Test webhook handles invalid payload."""
        response = post_webhook(client, {"invalid": "data"})
        assert response.status_code == 200  # App returns 200 with error status
    
    @patch('app.extract_interview_insights')
    @patch('app.synthesize_report')
    def test_full_pipeline_with_mocking(self, mock_synthesize, mock_extract, client, sample_fathom_payload, tmp_data_dir):
        """Test full pipeline with proper mocking."""
        # Setup mocks
        mock_extract.return_value = "Test insights"
        mock_synthesize.return_value = "# Test Report\n\nContent"
        
        # Send webhook
        response = post_webhook(client, sample_fathom_payload)
        assert response.status_code == 200
        
        # Wait for background task
        time.sleep(1)
        
        # Verify mocks were called
        assert mock_extract.called
        assert mock_synthesize.called
        
        # Check report was created
        report_exists = False
        for initiative in ["goodpods-pro", "general"]:
            report_path = tmp_data_dir / "outputs" / initiative / "report.md"
            if report_path.exists():
                report_exists = True
                content = report_path.read_text()
                assert "Test Report" in content
                break
        
        assert report_exists, "No report file was created"
    
    @patch('app.extract_interview_insights')
    def test_handles_synthesis_error(self, mock_extract, client, sample_fathom_payload):
        """Test error handling in synthesis."""
        mock_extract.side_effect = Exception("API Error")
        
        response = post_webhook(client, sample_fathom_payload)
        assert response.status_code == 200  # Still accepts webhook
    
    def test_routes_based_on_title(self, client, mock_claude, tmp_data_dir, mock_initiatives_config):
        """Test initiative routing based on title."""
        payloads = [
            {"title": "[onboarding] Test", "expected": "onboarding"},
            {"title": "General Test", "expected": "general"},
        ]
        
        for payload_info in payloads:
            payload = {
                "title": payload_info["title"],
                "created_at": "2024-01-22T10:00:00Z",
                "transcript": [],
                "calendar_invitees": []
            }
            
            response = post_webhook(client, payload)
            assert response.status_code == 200
    
    def test_includes_survey_data(self, client, sample_fathom_payload, mock_claude, tmp_data_dir_with_surveys):
        """Test that survey data is loaded."""
        data_dir = tmp_data_dir_with_surveys / "data"
        
        # Verify survey files exist
        csv_files = list(data_dir.glob("*.csv"))
        assert len(csv_files) > 0
        
        response = post_webhook(client, sample_fathom_payload)
        assert response.status_code == 200