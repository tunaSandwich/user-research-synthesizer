from anthropic import Anthropic
from datetime import datetime
from typing import List, Tuple, Dict, Any
import logging

from fathom import Interview
from config import settings
from prompts import (
    RESEARCH_ANALYST_SYSTEM,
    EXTRACT_INTERVIEW_PROMPT,
    SYNTHESIZE_REPORT_PROMPT,
)

logger = logging.getLogger(__name__)


def get_interviewee_name(interview: Interview) -> str:
    """Extract interviewee name from interview object."""
    if interview.interviewees:
        return interview.interviewees[0].get("name", "Unknown")
    return "Unknown participant"


def format_action_items(items: List[str]) -> str:
    """Format action items list for prompt."""
    if not items:
        return "None mentioned"
    return "\n".join(f"- {item}" for item in items)


def get_date_range(analyses: List[Dict[str, Any]]) -> str:
    """Get date range string from list of analyses."""
    if not analyses:
        return "N/A"
    dates = [a['date'] for a in analyses]
    return f"{min(dates)} to {max(dates)}"


def extract_interview_insights(interview: Interview) -> str:
    """
    Call Claude to extract key insights, quotes, and themes from a single interview.
    Returns markdown-formatted insights.
    """
    client = Anthropic(api_key=settings.anthropic_api_key)
    
    try:
        response = client.messages.create(
            model="claude-3-opus-20240229",
            max_tokens=3000,
            temperature=0.3,
            system=RESEARCH_ANALYST_SYSTEM,
            messages=[{
                "role": "user", 
                "content": EXTRACT_INTERVIEW_PROMPT.format(
                    title=interview.title,
                    date=interview.date.strftime('%Y-%m-%d'),
                    interviewee_name=get_interviewee_name(interview),
                    transcript=interview.transcript_text,
                    fathom_summary=interview.summary or "Not provided",
                    action_items=format_action_items(interview.action_items)
                )
            }]
        )
        
        return response.content[0].text
    except Exception as e:
        logger.error(f"Error extracting interview insights: {e}")
        raise


def synthesize_full_report(
    interview_analyses: List[Dict[str, Any]],
    survey_data: List[Tuple[str, str]],
    initiative: Dict[str, str]
) -> str:
    """
    Generate complete synthesis report from ALL interviews + survey data.
    Called after each new interview is processed.
    """
    client = Anthropic(api_key=settings.anthropic_api_key)
    
    # Check for large interview counts
    if len(interview_analyses) > 20:
        logger.warning(
            f"Processing {len(interview_analyses)} interviews. "
            "Consider summarizing older interviews to manage context window."
        )
    
    # Format interview analyses for prompt
    formatted_interviews = ""
    for item in interview_analyses:
        formatted_interviews += f"""
### Interview: {item['date']} - {item['interviewee']}

{item['analysis']}

---
"""
    
    # Format survey data
    formatted_surveys = "No survey data provided."
    if survey_data:
        formatted_surveys = ""
        for filename, content in survey_data:
            # Limit survey content to manage context
            formatted_surveys += f"### {filename}\n\n{content[:3000]}\n\n"
    
    try:
        response = client.messages.create(
            model="claude-3-opus-20240229",
            max_tokens=8000,
            temperature=0.3,
            system=RESEARCH_ANALYST_SYSTEM,
            messages=[{
                "role": "user",
                "content": SYNTHESIZE_REPORT_PROMPT.format(
                    initiative_name=initiative['name'],
                    initiative_description=initiative['description'],
                    interview_analyses=formatted_interviews,
                    survey_data=formatted_surveys,
                    interview_count=len(interview_analyses),
                    timestamp=datetime.now().strftime('%Y-%m-%d %H:%M'),
                    date_range=get_date_range(interview_analyses),
                    survey_file_list=", ".join(f[0] for f in survey_data) if survey_data else "None"
                )
            }]
        )
        
        return response.content[0].text
    except Exception as e:
        logger.error(f"Error synthesizing report: {e}")
        raise