from anthropic import Anthropic
from datetime import datetime
from typing import Optional, List, Tuple
import logging

from fathom import Interview
from config import settings

logger = logging.getLogger(__name__)


def extract_interview_insights(interview: Interview) -> str:
    """
    Call Claude to extract key insights, quotes, and themes from a single interview.
    Returns markdown-formatted insights.
    """
    client = Anthropic(api_key=settings.anthropic_api_key)
    
    interviewee_info = "Unknown participant"
    if interview.interviewees:
        first_interviewee = interview.interviewees[0]
        interviewee_info = first_interviewee.get("name", "Unknown")
    
    prompt = f"""Analyze this user research interview transcript and extract key insights.

Interview Title: {interview.title}
Date: {interview.date.strftime('%Y-%m-%d')}
Participants: {interviewee_info}

TRANSCRIPT:
{interview.transcript_text}

ACTION ITEMS MENTIONED:
{chr(10).join(interview.action_items) if interview.action_items else "None"}

Please provide a structured analysis with:
1. Context about the interviewee (role, company if mentioned, relevant background)
2. 3-5 key insights discovered
3. 2-3 notable direct quotes that exemplify important points
4. Any patterns or themes that emerge

Format as markdown suitable for inclusion in a research report. Be concise but comprehensive."""

    try:
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=2000,
            temperature=0.3,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return response.content[0].text
    except Exception as e:
        logger.error(f"Error extracting interview insights: {e}")
        raise


def synthesize_report(
    existing_report: Optional[str],
    new_interview_insights: str,
    survey_data: List[Tuple[str, str]],
    initiative_context: str,
    interview: Interview
) -> str:
    """
    Call Claude to merge new interview into existing report.
    If no existing report, generate initial report structure.
    Returns complete updated report as markdown.
    """
    client = Anthropic(api_key=settings.anthropic_api_key)
    
    survey_section = ""
    if survey_data:
        survey_section = "\n\nSURVEY DATA FILES:\n"
        for filename, content in survey_data:
            survey_section += f"\n--- {filename} ---\n{content[:2000]}\n"
    
    interviewee_info = "Unknown participant"
    if interview.interviewees:
        first_interviewee = interview.interviewees[0]
        interviewee_info = f"{first_interviewee.get('name', 'Unknown')}"
    
    if existing_report:
        prompt = f"""You are updating an existing user research report with insights from a new interview.

INITIATIVE CONTEXT:
{initiative_context}

EXISTING REPORT:
{existing_report}

NEW INTERVIEW INSIGHTS:
Date: {interview.date.strftime('%Y-%m-%d')}
Interviewee: {interviewee_info}
{new_interview_insights}

{survey_section}

Please update the report by:
1. Adding the new interview to the Interview Log section (newest first)
2. Integrating new insights into the Key Themes section
3. Updating Survey Insights if relevant (keep separate from interview insights)
4. Adding any new Open Questions that emerged
5. Preserving all existing insights - do not overwrite, only augment
6. Note any contradictions or tensions between interviews

Return the complete updated report in markdown format.
Use the exact format structure from the existing report.
Update the "Last updated" timestamp to: {datetime.now().strftime('%Y-%m-%d %H:%M')}"""
    else:
        prompt = f"""Create a new user research synthesis report.

INITIATIVE CONTEXT:
{initiative_context}

FIRST INTERVIEW INSIGHTS:
Date: {interview.date.strftime('%Y-%m-%d')}
Interviewee: {interviewee_info}
{new_interview_insights}

{survey_section}

Create a report following this exact structure:

# [Initiative Name from Context]

> Auto-generated synthesis from user interviews and survey data.  
> Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Key Themes

[Numbered list of major themes with supporting evidence from the interview]

## Survey Insights

[Summary of survey data if provided, kept separate from interview insights]

## Open Questions

[Questions that emerged from research, areas needing more exploration]

---

## Interview Log

### {interview.date.strftime('%B %d, %Y')}: [Interviewee Name] ([Role], [Company])

**Context**: [Brief context about the interviewee]

**Key Insights**:
- [Insight 1]
- [Insight 2]
- [etc.]

**Notable Quotes**:
> "[Quote 1]"

> "[Quote 2]"

---

Please generate the complete report in this format."""

    try:
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=4000,
            temperature=0.3,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return response.content[0].text
    except Exception as e:
        logger.error(f"Error synthesizing report: {e}")
        raise