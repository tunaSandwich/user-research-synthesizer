from pathlib import Path
from typing import Optional, List, Tuple, Dict, Any
from datetime import datetime
import json
import logging
import re

from fathom import Interview

logger = logging.getLogger(__name__)


def save_interview(interview: Interview, raw_payload: dict, analysis: str) -> Path:
    """
    Save interview data + analysis as JSON.
    
    Filename format: {date}-{interviewee_name_slug}.json
    Example: 2024-01-15-sarah-chen.json
    
    Contents:
    {
        "saved_at": "ISO timestamp",
        "date": "2024-01-15",
        "interviewee": "Sarah Chen",
        "analysis": "... extracted insights markdown ...",
        "interview": { serialized Interview },
        "raw_payload": { original Fathom payload }
    }
    
    Returns path to saved file.
    """
    from config import settings
    
    # Create interviews directory if it doesn't exist
    interviews_dir = settings.interviews_dir
    interviews_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate filename
    date_str = interview.date.strftime('%Y-%m-%d')
    
    # Get interviewee name and create slug
    interviewee_name = "unknown"
    if interview.interviewees:
        first_interviewee = interview.interviewees[0]
        interviewee_name = first_interviewee.get("name", "unknown")
    
    # Create slug from name (lowercase, replace spaces with hyphens, remove special chars)
    name_slug = re.sub(r'[^a-z0-9-]', '', interviewee_name.lower().replace(' ', '-'))
    filename = f"{date_str}-{name_slug}.json"
    
    # Handle duplicates by adding a counter
    file_path = interviews_dir / filename
    counter = 1
    while file_path.exists():
        filename = f"{date_str}-{name_slug}-{counter}.json"
        file_path = interviews_dir / filename
        counter += 1
    
    # Prepare data to save
    data = {
        "saved_at": datetime.now().isoformat(),
        "date": date_str,
        "interviewee": interviewee_name,
        "analysis": analysis,
        "interview": {
            "id": interview.id,
            "title": interview.title,
            "date": interview.date.isoformat(),
            "video_url": interview.video_url,
            "transcript_text": interview.transcript_text,
            "summary": interview.summary,
            "action_items": interview.action_items,
            "interviewees": interview.interviewees,
        },
        "raw_payload": raw_payload
    }
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved interview to {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"Error saving interview to {file_path}: {e}")
        raise


def load_all_interviews() -> List[Dict[str, Any]]:
    """
    Load all saved interviews from interviews/ directory.
    Returns list of interview dicts, sorted by date ascending (oldest first).
    """
    from config import settings
    
    interviews_dir = settings.interviews_dir
    interviews = []
    
    if not interviews_dir.exists():
        logger.warning(f"Interviews directory {interviews_dir} does not exist")
        return interviews
    
    for file_path in interviews_dir.glob("*.json"):
        if file_path.name == '.gitkeep':
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                interviews.append(data)
                logger.info(f"Loaded interview from {file_path.name}")
        except Exception as e:
            logger.error(f"Error loading interview from {file_path}: {e}")
    
    # Sort by interview date (oldest first)
    interviews.sort(key=lambda x: x['interview']['date'])
    
    return interviews


def save_synthesis_report(content: str) -> Path:
    """
    Save synthesis report with timestamp filename.
    
    Filename format: {YYYY-MM-DD-HH-MM}.md
    Example: 2024-01-15-10-55.md
    
    Returns path to saved file.
    """
    from config import settings
    
    outputs_dir = settings.outputs_dir
    outputs_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate timestamp filename
    timestamp = datetime.now().strftime('%Y-%m-%d-%H-%M')
    filename = f"{timestamp}.md"
    file_path = outputs_dir / filename
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Saved synthesis report to {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"Error saving synthesis report to {file_path}: {e}")
        raise


def get_latest_report() -> Optional[str]:
    """
    Load the most recent synthesis report.
    Returns content or None if no reports exist.
    Useful for debugging/comparison.
    """
    from config import settings
    
    outputs_dir = settings.outputs_dir
    
    if not outputs_dir.exists():
        logger.info(f"Outputs directory {outputs_dir} does not exist")
        return None
    
    # Find all markdown files
    md_files = list(outputs_dir.glob("*.md"))
    
    if not md_files:
        logger.info("No synthesis reports found")
        return None
    
    # Sort by filename (which includes timestamp) to get the latest
    latest_file = sorted(md_files)[-1]
    
    try:
        with open(latest_file, 'r', encoding='utf-8') as f:
            content = f.read()
            logger.info(f"Loaded latest report from {latest_file.name}")
            return content
    except Exception as e:
        logger.error(f"Error loading latest report from {latest_file}: {e}")
        return None


def load_survey_data(data_dir: Path = Path("data")) -> List[Tuple[str, str]]:
    """
    Load all CSV/MD files from data/ directory.
    Returns list of (filename, content) tuples.
    """
    survey_data = []
    
    if not data_dir.exists():
        logger.warning(f"Data directory {data_dir} does not exist")
        return survey_data
    
    patterns = ['*.csv', '*.md', '*.txt']
    
    for pattern in patterns:
        for file_path in data_dir.glob(pattern):
            if file_path.name == '.gitkeep':
                continue
                
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    survey_data.append((file_path.name, content))
                    logger.info(f"Loaded survey data from {file_path.name}")
            except Exception as e:
                logger.error(f"Error loading {file_path}: {e}")
    
    return survey_data