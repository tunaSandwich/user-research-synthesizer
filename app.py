from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import JSONResponse
import logging
import json
from typing import Dict, Any
from pathlib import Path

from config import settings
from fathom import FathomWebhookPayload, Interview
from reports import save_interview, load_all_interviews, save_synthesis_report, load_survey_data
from synthesis import extract_interview_insights, synthesize_full_report

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Research Synthesizer", version="1.0.0")


def load_initiative() -> Dict[str, str]:
    """Load initiative config from config.json"""
    config_path = Path("config.json")
    if not config_path.exists():
        return {
            "name": "General Research",
            "description": "User research interviews"
        }
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config.get("initiative", {
            "name": "General Research",
            "description": "User research interviews"
        })
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        return {
            "name": "General Research",
            "description": "User research interviews"
        }


async def process_interview(payload_dict: Dict[str, Any]):
    """Process interview in background to return webhook response quickly"""
    logger.info("Starting background interview processing...")
    try:
        # 1. Parse Fathom payload
        payload = FathomWebhookPayload(**payload_dict)
        interview = Interview.from_fathom_payload(payload)
        
        logger.info(f"Processing interview: {interview.title} from {interview.date}")
        
        # 2. Extract insights from new interview
        logger.info("Extracting insights from interview...")
        new_analysis = extract_interview_insights(interview)
        
        # 3. Save raw interview + analysis
        logger.info("Saving interview and analysis...")
        save_interview(interview, payload_dict, new_analysis)
        
        # 4. Load ALL interviews
        logger.info("Loading all interviews...")
        all_interviews = load_all_interviews()
        
        # 5. Load survey data
        logger.info("Loading survey data...")
        survey_data = load_survey_data(settings.data_dir)
        
        # 6. Load initiative config
        initiative = load_initiative()
        
        # 7. Generate full synthesis from all data
        logger.info(f"Generating synthesis report from {len(all_interviews)} interviews...")
        report = synthesize_full_report(
            interview_analyses=all_interviews,
            survey_data=survey_data,
            initiative=initiative
        )
        
        # 8. Save timestamped report
        report_path = save_synthesis_report(report)
        
        logger.info(f"Successfully generated report: {report_path}")
        
    except Exception as e:
        logger.error(f"Error processing interview: {e}", exc_info=True)


@app.post("/webhook/fathom")
async def handle_fathom_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Handle Fathom webhook:
    1. Parse Fathom payload
    2. Extract insights from new interview  
    3. Save raw interview + analysis
    4. Load ALL interviews
    5. Load survey data
    6. Generate full synthesis report
    7. Save timestamped report
    
    Returns quickly to satisfy webhook timeout requirements.
    """
    try:
        payload_dict = await request.json()
        
        # TODO: Validate webhook signature if secret is configured
        if settings.fathom_webhook_secret:
            signature = request.headers.get("X-Fathom-Signature")
            # Implement signature validation
        
        # Process in background to return quickly
        background_tasks.add_task(process_interview, payload_dict)
        
        return JSONResponse(
            status_code=200,
            content={"status": "accepted", "message": "Webhook received and processing"}
        )
        
    except Exception as e:
        logger.error(f"Error handling webhook: {e}", exc_info=True)
        return JSONResponse(
            status_code=200,
            content={"status": "error", "message": "Webhook processing failed but acknowledged"}
        )


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "service": "research-synthesizer"}


@app.get("/")
async def root():
    """Root endpoint with service info"""
    return {
        "service": "Research Synthesizer",
        "version": "1.0.0",
        "endpoints": {
            "webhook": "/webhook/fathom",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)