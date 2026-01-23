from pathlib import Path
from typing import Optional, List, Tuple
import logging

logger = logging.getLogger(__name__)


def load_report(initiative: str, outputs_dir: Path = Path("outputs")) -> Optional[str]:
    """Load existing report.md for initiative, return None if doesn't exist"""
    report_path = outputs_dir / initiative / "report.md"
    
    if not report_path.exists():
        logger.info(f"No existing report found at {report_path}")
        return None
    
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()
            logger.info(f"Loaded existing report from {report_path}")
            return content
    except Exception as e:
        logger.error(f"Error loading report from {report_path}: {e}")
        return None


def save_report(initiative: str, content: str, outputs_dir: Path = Path("outputs")) -> Path:
    """Save report.md, create directories if needed, return path"""
    report_dir = outputs_dir / initiative
    report_dir.mkdir(parents=True, exist_ok=True)
    
    report_path = report_dir / "report.md"
    
    try:
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Saved report to {report_path}")
        return report_path
    except Exception as e:
        logger.error(f"Error saving report to {report_path}: {e}")
        raise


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