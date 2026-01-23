"""Unit tests for Fathom webhook payload parsing."""
import pytest
from datetime import datetime
from pydantic import ValidationError

from fathom import FathomWebhookPayload, Interview


class TestFathomPayloadParsing:
    """Test Fathom webhook payload parsing functionality."""
    
    def test_parses_valid_payload(self, sample_fathom_payload):
        """Test parsing of valid Fathom payload into Interview object."""
        payload = FathomWebhookPayload(**sample_fathom_payload)
        interview = Interview.from_fathom_payload(payload)
        
        assert isinstance(interview, Interview)
        assert interview.title == "[goodpods-pro] User Research - Jane Smith"
        assert isinstance(interview.date, datetime)
        assert len(interview.interviewees) == 1
        assert interview.interviewees[0]["name"] == "Jane Smith"
        assert interview.interviewees[0]["email"] == "jane.smith@external.com"
        assert interview.interviewer["name"] == "Alex Researcher"
        assert len(interview.speakers) > 0
        assert "Alex" in interview.speakers
        assert "Jane" in interview.speakers
        assert len(interview.action_items) == 0
    
    def test_extracts_meeting_title(self, sample_fathom_payload):
        """Test that meeting title is correctly extracted from payload."""
        payload = FathomWebhookPayload(**sample_fathom_payload)
        interview = Interview.from_fathom_payload(payload)
        
        assert interview.title == sample_fathom_payload["title"]
        assert "[goodpods-pro]" in interview.title
    
    def test_extracts_transcript_as_formatted_text(self, sample_fathom_payload):
        """Test transcript conversion to readable formatted text."""
        payload = FathomWebhookPayload(**sample_fathom_payload)
        interview = Interview.from_fathom_payload(payload)
        
        assert "Alex: Hi Jane, thanks for taking the time today" in interview.transcript_text
        assert "Jane: Of course! I've been using various podcast apps" in interview.transcript_text
        assert "\n\n" in interview.transcript_text  # Check for proper spacing
        
        # Verify all transcript entries are included
        for entry in sample_fathom_payload["transcript"]:
            assert entry["text"] in interview.transcript_text
    
    def test_extracts_external_attendees_only(self):
        """Test that only external attendees are included in interviewees."""
        payload_data = {
            "title": "Test Meeting",
            "created_at": datetime.now().isoformat() + "Z",
            "calendar_invitees": [
                {"name": "External User", "email": "external@outside.com", "is_external": True},
                {"name": "Internal User 1", "email": "internal1@company.com", "is_external": False},
                {"name": "Another External", "email": "external2@outside.com", "is_external": True},
                {"name": "Internal User 2", "email": "internal2@company.com", "is_external": False},
            ],
            "transcript": [],
            "action_items": []
        }
        
        payload = FathomWebhookPayload(**payload_data)
        interview = Interview.from_fathom_payload(payload)
        
        assert len(interview.interviewees) == 2
        assert interview.interviewees[0]["name"] == "External User"
        assert interview.interviewees[1]["name"] == "Another External"
        
        # Verify no internal users included
        interviewee_names = [i["name"] for i in interview.interviewees]
        assert "Internal User 1" not in interviewee_names
        assert "Internal User 2" not in interviewee_names
    
    def test_handles_missing_action_items(self, sample_fathom_payload_minimal):
        """Test graceful handling of missing action_items field."""
        # Remove action_items if it exists
        if "action_items" in sample_fathom_payload_minimal:
            del sample_fathom_payload_minimal["action_items"]
        
        payload = FathomWebhookPayload(**sample_fathom_payload_minimal)
        interview = Interview.from_fathom_payload(payload)
        
        assert interview.action_items == []
    
    def test_handles_empty_transcript(self, sample_fathom_payload_minimal):
        """Test graceful handling of empty transcript."""
        payload = FathomWebhookPayload(**sample_fathom_payload_minimal)
        interview = Interview.from_fathom_payload(payload)
        
        assert interview.transcript_text == ""
        assert interview.speakers == []
    
    def test_rejects_malformed_payload(self):
        """Test that malformed payload raises ValidationError."""
        malformed_payload = {"garbage": "data", "random": 123}
        
        with pytest.raises(ValidationError) as exc_info:
            FathomWebhookPayload(**malformed_payload)
        
        # Verify the error mentions required fields
        error_str = str(exc_info.value)
        assert "title" in error_str.lower() or "required" in error_str.lower()
    
    def test_rejects_missing_required_fields(self):
        """Test that missing required fields raise ValidationError with clear message."""
        # Missing title
        no_title = {
            "created_at": datetime.now().isoformat() + "Z",
            "transcript": []
        }
        
        with pytest.raises(ValidationError) as exc_info:
            FathomWebhookPayload(**no_title)
        
        assert "title" in str(exc_info.value).lower()
        
        # Missing transcript
        no_transcript = {
            "title": "Test Meeting",
            "created_at": datetime.now().isoformat() + "Z"
        }
        
        with pytest.raises(ValidationError) as exc_info:
            FathomWebhookPayload(**no_transcript)
        
        assert "transcript" in str(exc_info.value).lower()
    
    def test_handles_missing_recorded_by(self, sample_fathom_payload_minimal):
        """Test handling of missing recorded_by field."""
        payload = FathomWebhookPayload(**sample_fathom_payload_minimal)
        interview = Interview.from_fathom_payload(payload)
        
        assert interview.interviewer is None
    
    def test_parses_action_items(self, sample_fathom_payload_no_prefix):
        """Test parsing of action items from payload."""
        payload = FathomWebhookPayload(**sample_fathom_payload_no_prefix)
        interview = Interview.from_fathom_payload(payload)
        
        assert len(interview.action_items) == 1
        assert "Follow up with demo" in interview.action_items[0]
    
    def test_date_parsing(self, sample_fathom_payload):
        """Test that created_at is properly parsed as datetime."""
        payload = FathomWebhookPayload(**sample_fathom_payload)
        interview = Interview.from_fathom_payload(payload)
        
        assert isinstance(interview.date, datetime)
        # Verify it's a recent date (within last hour for test data)
        time_diff = datetime.now() - interview.date.replace(tzinfo=None)
        assert time_diff.total_seconds() < 3600  # Less than 1 hour old