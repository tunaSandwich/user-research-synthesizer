"""Shared fixtures for pytest test suite."""
import pytest
import json
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set test environment before imports
os.environ["ANTHROPIC_API_KEY"] = "test-key-for-testing"

from app import app
from config import Settings


@pytest.fixture
def sample_fathom_payload():
    """
    Returns a realistic (but sanitized) Fathom webhook payload dict.
    
    Contains:
    - title with initiative prefix [goodpods-pro]
    - ISO timestamp for created_at
    - recorded_by with name and email
    - calendar_invitees with at least one external attendee
    - realistic transcript with 3-4 speaker turns
    - default_summary with markdown formatting
    - empty action_items list
    """
    return {
        "title": "[goodpods-pro] User Research - Jane Smith",
        "created_at": datetime.now().isoformat() + "Z",
        "recorded_by": {
            "name": "Alex Researcher",
            "email": "alex@company.com"
        },
        "calendar_invitees": [
            {
                "name": "Jane Smith",
                "email": "jane.smith@external.com",
                "is_external": True
            },
            {
                "name": "Alex Researcher",
                "email": "alex@company.com",
                "is_external": False
            }
        ],
        "transcript": [
            {
                "speaker": {"display_name": "Alex"},
                "text": "Hi Jane, thanks for taking the time today. Can you tell me about your experience with podcast discovery features?",
                "timestamp": "00:00:10"
            },
            {
                "speaker": {"display_name": "Jane"},
                "text": "Of course! I've been using various podcast apps for years. The main challenge I face is finding new shows that match my specific interests. Most apps just show trending or popular podcasts, but I'm looking for niche content.",
                "timestamp": "00:00:25"
            },
            {
                "speaker": {"display_name": "Alex"},
                "text": "That's interesting. What would an ideal discovery feature look like for you?",
                "timestamp": "00:00:45"
            },
            {
                "speaker": {"display_name": "Jane"},
                "text": "I'd love something that learns from my listening habits - not just the shows I subscribe to, but the specific episodes I complete versus skip. Also, being able to filter by episode length would be great since I have different needs for commutes versus long drives.",
                "timestamp": "00:01:00"
            }
        ],
        "default_summary": {
            "markdown_formatted": "## Interview Summary\n\n**Participant:** Jane Smith\n**Topic:** Podcast Discovery Features\n\n### Key Points:\n- User struggles with finding niche content\n- Current discovery features focus too much on trending/popular shows\n- Wants personalized recommendations based on listening completion rates\n- Episode length filtering is a desired feature"
        },
        "action_items": []
    }


@pytest.fixture
def sample_fathom_payload_minimal():
    """
    Returns a minimal Fathom webhook payload with empty/missing optional fields.
    
    Used for testing graceful handling of incomplete data:
    - No action_items key
    - Empty transcript
    - No recorded_by field
    - Minimal calendar_invitees
    """
    return {
        "title": "[general] Quick Chat",
        "created_at": datetime.now().isoformat() + "Z",
        "calendar_invitees": [],
        "transcript": [],
        "default_summary": {
            "markdown_formatted": "Empty interview"
        }
    }


@pytest.fixture
def sample_fathom_payload_no_prefix():
    """
    Returns a valid payload but with no initiative prefix in the title.
    
    Should default to 'general' initiative when processed.
    """
    return {
        "title": "General Interview - John Doe",
        "created_at": datetime.now().isoformat() + "Z",
        "recorded_by": {
            "name": "Sarah Interviewer",
            "email": "sarah@company.com"
        },
        "calendar_invitees": [
            {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "is_external": True
            }
        ],
        "transcript": [
            {
                "speaker": {"display_name": "Sarah"},
                "text": "Thanks for joining, John. What brings you to our product?",
                "timestamp": "00:00:05"
            },
            {
                "speaker": {"display_name": "John"},
                "text": "I heard about it from a colleague and wanted to see if it could help with our workflow challenges.",
                "timestamp": "00:00:15"
            },
            {
                "speaker": {"display_name": "Sarah"},
                "text": "What specific challenges are you facing?",
                "timestamp": "00:00:25"
            },
            {
                "speaker": {"display_name": "John"},
                "text": "Mainly around team collaboration and keeping track of project status across different departments.",
                "timestamp": "00:00:35"
            }
        ],
        "action_items": [
            {
                "description": "Follow up with demo of collaboration features",
                "assignee": "Sales Team",
                "completed": False
            }
        ]
    }


@pytest.fixture(autouse=True)
def mock_claude(mocker, request):
    """
    Mock the synthesis functions that call Claude API.
    
    Returns predictable markdown strings as "synthesized" reports.
    Can be configured to return different content if needed.
    
    Usage:
        def test_something(mock_claude):
            mock_claude.extract_interview_insights.return_value = "Custom insights"
            mock_claude.synthesize_report.return_value = "Custom report"
    """
    # Skip mocking for specific test modules that don't need it
    if request.module.__name__ in ['tests.test_config', 'tests.test_fathom', 'tests.test_reports']:
        class NoMock:
            extract_interview_insights = None
            synthesize_report = None
        yield NoMock()
        return
    
    # Patch at the import locations in app.py
    mock_extract = mocker.patch('app.extract_interview_insights')
    mock_synthesize = mocker.patch('app.synthesize_report')
    
    mock_extract.return_value = """
## Interview Insights

**Context**: The interviewee is an experienced podcast user looking for better discovery features.

**Key Insights**:
- Users want personalized recommendations based on listening completion rates
- Episode length filtering is important for different listening contexts
- Niche content discovery is underserved by current trending-focused features

**Notable Quotes**:
> "Most apps just show trending or popular podcasts, but I'm looking for niche content."
> "I'd love something that learns from my listening habits - not just the shows I subscribe to, but the specific episodes I complete versus skip."
"""
    
    mock_synthesize.return_value = """# Test Initiative Report

> Auto-generated synthesis from user interviews and survey data.  
> Last updated: {timestamp}

## Key Themes

1. **Personalization is Key**: Users want recommendations based on actual listening behavior, not just subscriptions
2. **Niche Content Discovery**: Current discovery features over-index on popular content
3. **Context-Aware Features**: Different listening contexts (commute vs long drive) require different content

## Survey Insights

Survey data shows 73% of users struggle with podcast discovery, with niche content being the biggest gap.

## Open Questions

1. How can we better surface niche content without overwhelming users?
2. What signals beyond completion rate could improve recommendations?

---

## Interview Log

### {date}: Jane Smith (Podcast User, Independent)

**Context**: Experienced podcast user seeking better discovery features

**Key Insights**:
- Wants personalized recommendations based on completion rates
- Needs episode length filtering
- Struggles to find niche content

**Notable Quotes**:
> "Most apps just show trending or popular podcasts, but I'm looking for niche content."
""".replace("{timestamp}", datetime.now().strftime('%Y-%m-%d %H:%M')).replace("{date}", datetime.now().strftime('%B %d, %Y'))
    
    class MockClaude:
        extract_interview_insights = mock_extract
        synthesize_report = mock_synthesize
    
    yield MockClaude()


@pytest.fixture
def tmp_data_dir(tmp_path, monkeypatch):
    """
    Creates temporary data/ and outputs/ directories for testing.
    
    - Creates temp directories using pytest's tmp_path
    - Monkeypatches settings to use these temp paths
    - Returns the tmp_path for assertions
    - Cleanup is handled automatically by pytest
    """
    data_dir = tmp_path / "data"
    outputs_dir = tmp_path / "outputs"
    
    data_dir.mkdir()
    outputs_dir.mkdir()
    
    monkeypatch.setattr("config.settings.data_dir", data_dir)
    monkeypatch.setattr("config.settings.outputs_dir", outputs_dir)
    
    return tmp_path


@pytest.fixture
def tmp_data_dir_with_surveys(tmp_data_dir):
    """
    Extends tmp_data_dir by adding sample survey data files.
    
    Creates:
    - data/survey_q4.csv with sample survey responses
    - data/researcher_notes.md with sample markdown content
    """
    data_dir = tmp_data_dir / "data"
    
    survey_csv = data_dir / "survey_q4.csv"
    survey_csv.write_text("""Response ID,Timestamp,Feature Request,Pain Point,NPS Score
1,2024-01-10 09:00:00,Better search filters,Discovery is hard,7
2,2024-01-10 10:30:00,Playlist sharing,Can't share with friends,8
3,2024-01-10 14:15:00,Offline mode improvements,Downloads fail often,5
4,2024-01-11 11:00:00,Smart recommendations,Too much popular content,6
""")
    
    notes_md = data_dir / "researcher_notes.md"
    notes_md.write_text("""# Researcher Notes - Q4 User Research

## Common Themes
- Discovery remains the top user concern
- Social features are increasingly requested
- Offline reliability needs improvement

## Recommendations
1. Prioritize discovery algorithm improvements
2. Consider social sharing features for Q1
3. Investigate download failure root causes
""")
    
    return tmp_data_dir


@pytest.fixture
def client(tmp_data_dir, mock_claude, monkeypatch):
    """
    FastAPI TestClient configured with temp directories and mocked Claude.
    
    - Uses tmp_data_dir for file operations
    - Claude API calls are mocked
    - Returns configured TestClient instance
    - Works with async endpoints
    """
    # Set test API key to avoid validation errors
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-for-testing")
    
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def mock_initiatives_config(monkeypatch, request):
    """
    Mock the initiatives configuration for testing.
    
    Provides a test configuration with multiple initiatives.
    """
    # Skip for modules that don't need it
    if request.module.__name__ in ['tests.test_fathom', 'tests.test_reports']:
        return None
        
    test_config = {
        "initiatives": {
            "goodpods-pro": {
                "name": "GoodPods Pro Research",
                "description": "Research for premium podcast features"
            },
            "onboarding": {
                "name": "Onboarding Experience",
                "description": "New user onboarding flow research"
            },
            "general": {
                "name": "General Research",
                "description": "Miscellaneous user research"
            }
        },
        "default_initiative": "general"
    }
    
    # Patch both config and app module imports
    monkeypatch.setattr("config.load_initiatives", lambda: test_config)
    monkeypatch.setattr("app.load_initiatives", lambda: test_config)
    return test_config