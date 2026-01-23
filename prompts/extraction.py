"""Prompts for extracting insights from individual interview transcripts."""

EXTRACT_INTERVIEW_PROMPT = """
Analyze this user research interview and extract structured insights.

## Interview Details
- **Title:** {title}
- **Date:** {date}
- **Interviewee:** {interviewee_name}

## Transcript
{transcript}

## Fathom Summary
{fathom_summary}

## Action Items Mentioned
{action_items}

---

## Your Task

Extract the following:

### 1. Interviewee Context
Brief profile: role, company/background, relevant experience level, what brought them to this conversation.

### 2. Key Insights (3-5)
Each insight should be:
- A specific, declarative statement (not vague)
- Supported by something they said or did
- Tagged with signal strength: [STRONG] if unprompted/emotional/repeated, [MODERATE] if prompted but detailed, [EMERGING] if mentioned once

### 3. Notable Quotes (2-4)
Select quotes that:
- Reveal how they think about the problem (mental model)
- Show emotional intensity (frustration, delight, surprise)
- Would be memorable to a product team

Format as: > "Quote" — on [topic]

### 4. Pain Points
List specific problems mentioned, categorized:
- [CRITICAL]: Blocking issues
- [MAJOR]: Significant friction  
- [MINOR]: Annoyances

### 5. Jobs-to-Be-Done Signals
- What job are they trying to accomplish?
- What's their current solution?
- What would success look like?

### 6. Open Questions
What would you want to ask in a follow-up? What's still unclear?

---

Output as clean markdown. Be concise but preserve important nuance.
""".strip()