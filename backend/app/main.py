# from .utils import make_json_serializable, setup_logging
from backend.app.utils import make_json_serializable, setup_logging
from .schemas import HealthResponse, RunResponse, SampleResponse
from agent import CardioAgent
import os
import sys
import time
import tempfile
import logging
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


# Setup logging
logger = setup_logging()

# Initialize FastAPI
app = FastAPI(
    title="Cardiology AI Agent API",
    description="Backend API for cardiology patient analysis",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize CardioAgent
try:
    agent = CardioAgent(
        phenotype_artifacts_dir="models/phenotype",
        hypertensia_artifacts_dir="models/hypertensia"
    )
    logger.info("CardioAgent initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize CardioAgent: {e}")
    agent = None


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if agent is not None else "unhealthy",
        message="CardioAgent is ready" if agent is not None else "CardioAgent failed to initialize"
    )


@app.get("/api/sample", response_model=SampleResponse)
async def get_sample_response():
    """Get sample response structure"""
    return SampleResponse(
        patient_id="12",
        extracted={
            "patient_id": "12",
            "age": "45",
            "gender": "male",
            "bp_arm_dex_upper": "140",
            "bp_arm_dex_lower": "90"
        },
        phenotype={
            "patient_id": "12",
            "phenotype_cluster": 1,
            "rows_used": [0]
        },
        hypertensia={
            "patient_id": "12",
            "hypertensia_stage": 2,
            "stage_proba": [0.1, 0.3, 0.6],
            "rows_used": [0]
        },
        recommendations={
            "summary": "Patient with elevated blood pressure.",
            "lifestyle": "Reducing salt intake is recommended.",
            "monitoring": "Measure blood pressure twice a day.",
            "tests_to_discuss": "Discuss the need for additional tests with your doctor.",
            "doctor_questions": "Ask your doctor about target blood pressure values.",
            "red_flags_urgent": "Seek immediate medical attention if blood pressure exceeds 180/120.",
            "disclaimer": "This is educational information and does not replace medical advice."
        }
    )


@app.post("/api/run", response_model=RunResponse)
async def run_analysis(
    file: UploadFile = File(...),
    llm_model: Optional[str] = Form("gpt-4o-mini")
):
    """
    Main endpoint to process DOCX consultation file

    Args:
        file: DOCX file upload
        llm_model: LLM model to use (default: gpt-4o-mini)

    Returns:
        RunResponse with analysis results
    """
    request_id = f"req_{int(time.time() * 1000)}"
    start_time = time.time()

    logger.info(f"[{request_id}] Starting analysis request")
    logger.info(f"[{request_id}] File: {file.filename}, Model: {llm_model}")

    # Validate agent initialization
    if agent is None:
        logger.error(f"[{request_id}] Agent not initialized")
        raise HTTPException(
            status_code=500,
            detail="CardioAgent is not initialized. Check server logs."
        )

    # Validate file type
    if not file.filename.endswith('.docx'):
        logger.warning(f"[{request_id}] Invalid file type: {file.filename}")
        raise HTTPException(
            status_code=400,
            detail="Only .docx files are supported"
        )

    # Create temp file
    temp_file = None
    try:
        # Save uploaded file to temp location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name

        logger.info(f"[{request_id}] File saved to: {temp_path}")

        # Run the agent
        try:
            result = agent.run_from_docx(
                docx_path=temp_path,
                llm_model=llm_model
            )
            logger.info(f"[{request_id}] Analysis completed successfully")
        except Exception as e:
            logger.error(
                f"[{request_id}] Agent execution failed: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Analysis failed: {str(e)}"
            )

        # Convert to JSON-serializable format
        result_safe = make_json_serializable(result)

        # Calculate processing time
        processing_time = time.time() - start_time
        logger.info(
            f"[{request_id}] Total processing time: {processing_time:.2f}s")

        # Return response
        return RunResponse(
            patient_id=result_safe.get("patient_id", "unknown"),
            extracted=result_safe.get("extracted", {}),
            phenotype=result_safe.get("phenotype", {}),
            hypertensia=result_safe.get("hypertensia", {}),
            recommendations=result_safe.get("recommendations", {}),
            processing_time=processing_time,
            request_id=request_id
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"[{request_id}] Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error occurred: {str(e)}"
        )
    finally:
        # Clean up temp file
        if temp_file is not None:
            try:
                os.unlink(temp_path)
                logger.info(f"[{request_id}] Temp file deleted: {temp_path}")
            except Exception as e:
                logger.warning(
                    f"[{request_id}] Failed to delete temp file: {e}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

