from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import JSONResponse
import logging
from typing import Dict, Any

from config import settings, load_initiatives, detect_initiative
from fathom import FathomWebhookPayload, Interview
from reports import load_report, save_report, load_survey_data
from synthesis import extract_interview_insights, synthesize_report

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Research Synthesizer", version="1.0.0")


async def process_interview(payload_dict: Dict[str, Any]):
    """Process interview in background to return webhook response quickly"""
    logger.info("Starting background interview processing...")
    try:
        payload = FathomWebhookPayload(**payload_dict)
        interview = Interview.from_fathom_payload(payload)
        
        config = load_initiatives()
        initiative = detect_initiative(interview.title, config)
        logger.info(f"Detected initiative: {initiative} for meeting: {interview.title}")
        
        initiatives = config.get("initiatives", {})
        initiative_info = initiatives.get(initiative, {})
        initiative_context = f"{initiative_info.get('name', initiative)}: {initiative_info.get('description', '')}"
        
        existing_report = load_report(initiative, settings.outputs_dir)
        survey_data = load_survey_data(settings.data_dir)
        
        logger.info(f"Extracting insights from interview...")
        interview_insights = extract_interview_insights(interview)
        
        logger.info(f"Synthesizing report...")
        updated_report = synthesize_report(
            existing_report=existing_report,
            new_interview_insights=interview_insights,
            survey_data=survey_data,
            initiative_context=initiative_context,
            interview=interview
        )
        
        report_path = save_report(initiative, updated_report, settings.outputs_dir)
        logger.info(f"Successfully processed interview and saved report to {report_path}")
        
    except Exception as e:
        logger.error(f"Error processing interview: {e}", exc_info=True)


@app.post("/webhook/fathom")
async def handle_fathom_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Handle Fathom webhook:
    1. Parse and validate Fathom payload
    2. Detect initiative from meeting title
    3. Load existing report + survey data
    4. Call synthesis pipeline
    5. Save updated report
    6. Return 200 OK (Fathom expects quick response)
    """
    try:
        payload_dict = await request.json()
        
        if settings.fathom_webhook_secret:
            signature = request.headers.get("X-Fathom-Signature")
            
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