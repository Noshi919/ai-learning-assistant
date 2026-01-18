"""FastAPI main application."""
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from app.models import (
    ChatRequest, ChatResponse, LearnerProfile, StudyPlan, 
    ProgressLog, AssessmentResult, ContentInteraction
)
from app.database import db
from app.langgraph_workflow import process_message
from typing import Dict, Any, List, Optional
import uuid

app = FastAPI(
    title="AI Learning Assistant API",
    description="Personalized AI-powered study assistant with adaptive learning",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint - health check."""
    return {
        "status": "online",
        "message": "AI Learning Assistant API is running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for interacting with the AI learning assistant.
    
    Args:
        request: ChatRequest with message, session_id, and optional learner_id
    
    Returns:
        ChatResponse with AI response and metadata
    """
    try:
        # Process message through LangGraph workflow
        result = await process_message(
            message=request.message,
            session_id=request.session_id,
            learner_id=request.learner_id
        )
        
        return ChatResponse(
            response=result["response"],
            intent=result.get("intent"),
            session_id=result["session_id"],
            metadata=result.get("metadata")
        )
        
    except Exception as e:
        print(f"Error processing chat: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing your message: {str(e)}"
        )


@app.post("/session/new")
async def create_session():
    """Create a new session ID."""
    return {"session_id": str(uuid.uuid4())}


# Learner Profile Endpoints
@app.post("/profiles", response_model=LearnerProfile)
async def create_profile(profile: LearnerProfile):
    """Create a new learner profile."""
    profile_dict = profile.dict(exclude_unset=True)
    if "id" in profile_dict and not profile_dict["id"]:
        del profile_dict["id"]
    
    result = await db.create_learner_profile(profile_dict)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to create profile")
    return result


@app.get("/profiles/{learner_id}", response_model=LearnerProfile)
async def get_profile(learner_id: str):
    """Get learner profile by ID."""
    result = await db.get_learner_profile(learner_id)
    if not result:
        raise HTTPException(status_code=404, detail="Profile not found")
    return result


@app.patch("/profiles/{learner_id}", response_model=LearnerProfile)
async def update_profile(learner_id: str, profile_update: Dict[str, Any]):
    """Update learner profile."""
    result = await db.update_learner_profile(learner_id, profile_update)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to update profile")
    return result


# Study Plan Endpoints
@app.post("/study-plans", response_model=StudyPlan)
async def create_study_plan(plan: StudyPlan):
    """Create a new study plan."""
    plan_dict = plan.dict(exclude_unset=True)
    if "id" in plan_dict and not plan_dict["id"]:
        del plan_dict["id"]
        
    result = await db.create_study_plan(plan_dict)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to create study plan")
    return result


@app.get("/study-plans/active/{learner_id}", response_model=Optional[StudyPlan])
async def get_active_study_plan(learner_id: str):
    """Get active study plan for learner."""
    result = await db.get_active_study_plan(learner_id)
    return result


# Progress Log Endpoints
@app.post("/progress", response_model=ProgressLog)
async def log_progress(log: ProgressLog):
    """Log study progress."""
    log_dict = log.dict(exclude_unset=True)
    if "id" in log_dict and not log_dict["id"]:
        del log_dict["id"]
        
    result = await db.log_progress(log_dict)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to log progress")
    return result


@app.get("/progress/{learner_id}", response_model=List[ProgressLog])
async def get_progress_logs(learner_id: str):
    """Get progress logs for learner."""
    return await db.get_progress_logs(learner_id)


# Assessment Endpoints
@app.post("/assessments", response_model=AssessmentResult)
async def save_assessment(result: AssessmentResult):
    """Save assessment result."""
    result_dict = result.dict(exclude_unset=True)
    if "id" in result_dict and not result_dict["id"]:
        del result_dict["id"]
        
    saved = await db.save_assessment_result(result_dict)
    if not saved:
        raise HTTPException(status_code=400, detail="Failed to save assessment result")
    return saved


# Interaction Endpoints
@app.post("/interactions", response_model=ContentInteraction)
async def log_interaction(interaction: ContentInteraction):
    """Log content interaction."""
    interaction_dict = interaction.dict(exclude_unset=True)
    if "id" in interaction_dict and not interaction_dict["id"]:
        del interaction_dict["id"]
        
    result = await db.log_content_interaction(interaction_dict)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to log interaction")
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
