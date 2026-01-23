"""Prompts for generating the full research synthesis report."""

SYNTHESIZE_REPORT_PROMPT = """
Generate a comprehensive user research synthesis report from the provided interviews and survey data.

## Initiative Context
{initiative_name}: {initiative_description}

## Interview Analyses
{interview_analyses}

## Survey Data
{survey_data}

---

## Your Task

Create a research report following this structure:

# {initiative_name}

> Synthesis of {interview_count} user interviews and survey data.
> Generated: {timestamp}

## Executive Summary

3-5 sentences capturing the most important findings and their strategic implications. Lead with insight, not description.

## Key Themes

For each major theme (aim for 3-5):

### Theme: [Declarative statement of the theme]

**Evidence strength:** [Strong/Moderate/Emerging] — based on [X] of [Y] interviews
**Segments affected:** [Who this applies to]

[2-3 paragraph explanation with specific evidence]

**Supporting quotes:**
> "[Quote]" — [Interviewee name]

**Implication:** [What this means for product/strategy]

---

## Pain Point Summary

| Pain Point | Severity | Frequency | Representative Quote |
|------------|----------|-----------|---------------------|
| [Issue] | Critical/Major/Minor | X of Y interviews | "[Quote]" |

---

## Survey Insights

[Analysis of survey data, kept separate from interview findings]
[Note where survey data confirms or contradicts interview findings]

---

## Contradictions & Tensions

[Document where users disagreed, or where stated preferences conflict with behaviors]

---

## Open Questions

[Questions that emerged but weren't fully answered]
[Areas needing more research]

---

## Recommendations

### Immediate (This Sprint)
1. [Specific action with rationale]

### Near-Term (Next 30 Days)  
1. [Specific action with rationale]

### Requires More Research
1. [What to investigate further]

---

## Interview Log

[For each interview, newest first:]

### {date}: {interviewee_name}

**Context:** [One-line description]

**Key insights from this interview:**
- [Insight 1]
- [Insight 2]

---

## Appendix: Data Sources

- Interviews: {interview_count} ({date_range})
- Survey data: {survey_file_list}

---

## Quality Reminders

- Be specific, not generic. "Users want it easier" is bad. "4 of 6 users abandoned at the RSS step" is good.
- Show your confidence level. Don't overstate findings from limited data.
- Preserve contradictions. Don't artificially resolve tensions.
- Make recommendations actionable. Link each to specific evidence.
""".strip()