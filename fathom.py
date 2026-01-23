from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from dataclasses import dataclass


class Speaker(BaseModel):
    display_name: str


class TranscriptEntry(BaseModel):
    speaker: Speaker
    text: str
    timestamp: Optional[str] = None


class CalendarInvitee(BaseModel):
    name: str
    email: str
    is_external: bool = False


class RecordedBy(BaseModel):
    name: str
    email: str


class ActionItem(BaseModel):
    description: str
    assignee: Optional[str] = None
    completed: bool = False


class FathomWebhookPayload(BaseModel):
    title: str
    created_at: str
    calendar_invitees: List[CalendarInvitee] = []
    recorded_by: Optional[RecordedBy] = None
    transcript: List[TranscriptEntry]
    action_items: List[ActionItem] = []
    
    class Config:
        extra = 'allow'


@dataclass
class Interview:
    """Cleaned interview data extracted from Fathom webhook"""
    title: str
    date: datetime
    interviewees: List[Dict[str, str]]
    interviewer: Optional[Dict[str, str]]
    transcript_text: str
    speakers: List[str]
    action_items: List[str]
    
    @classmethod
    def from_fathom_payload(cls, payload: FathomWebhookPayload) -> 'Interview':
        """Parse Fathom webhook payload into Interview dataclass"""
        
        interviewees = [
            {"name": inv.name, "email": inv.email}
            for inv in payload.calendar_invitees
            if inv.is_external
        ]
        
        interviewer = None
        if payload.recorded_by:
            interviewer = {
                "name": payload.recorded_by.name,
                "email": payload.recorded_by.email
            }
        
        transcript_text = "\n\n".join([
            f"{entry.speaker.display_name}: {entry.text}"
            for entry in payload.transcript
        ])
        
        speakers = list(set([
            entry.speaker.display_name 
            for entry in payload.transcript
        ]))
        
        action_items = [
            item.description 
            for item in payload.action_items
        ]
        
        created_at = datetime.fromisoformat(
            payload.created_at.replace('Z', '+00:00')
        )
        
        return cls(
            title=payload.title,
            date=created_at,
            interviewees=interviewees,
            interviewer=interviewer,
            transcript_text=transcript_text,
            speakers=speakers,
            action_items=action_items
        )