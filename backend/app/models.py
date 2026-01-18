from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str = Field(..., description="User message")
    session_id: str = Field(..., description="Unique session identifier")
    learner_id: Optional[str] = Field(None, description="Learner ID if authenticated")


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str = Field(..., description="AI assistant response")
    intent: Optional[str] = Field(None, description="Detected user intent")
    session_id: str = Field(..., description="Session identifier")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class LearnerProfile(BaseModel):
    """Learner profile data model."""
    id: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    subjects: Optional[List[str]] = None
    goals: Optional[Dict[str, Any]] = None
    learning_style: Optional[str] = None
    daily_time_available: Optional[int] = None  # in minutes
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class StudyPlanItem(BaseModel):
    """Individual study plan item."""
    day: int
    topic: str
    subtopics: List[str]
    time_allocation: int  # minutes
    resources: List[str]


class StudyPlan(BaseModel):
    """Study plan data model."""
    id: Optional[str] = None
    learner_id: str
    subject: str
    goal: str
    deadline: Optional[date] = None
    daily_items: List[StudyPlanItem]
    status: str = "active"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ProgressLog(BaseModel):
    """Progress tracking log."""
    id: Optional[str] = None
    learner_id: str
    study_plan_id: Optional[str] = None
    topic: str
    time_spent: int  # minutes
    completion_status: str  # started, in_progress, completed
    notes: Optional[str] = None
    logged_at: Optional[datetime] = None


class Question(BaseModel):
    """Quiz question model."""
    question: str
    options: List[str]
    correct_answer: int  # index of correct option
    explanation: Optional[str] = None


class AssessmentResult(BaseModel):
    """Assessment result model."""
    id: Optional[str] = None
    learner_id: str
    study_plan_id: Optional[str] = None
    topic: str
    questions: List[Question]
    answers: List[int]  # indices of selected answers
    score: float
    accuracy: float
    weak_areas: List[str]
    completed_at: Optional[datetime] = None


class ContentInteraction(BaseModel):
    """Content interaction tracking."""
    id: Optional[str] = None
    learner_id: str
    content_type: str  # video, note, quiz
    content_id: str
    interaction_type: str  # viewed, completed, skipped
    duration: Optional[int] = None  # seconds
    feedback: Optional[str] = None
    interacted_at: Optional[datetime] = None


class ConversationMessage(BaseModel):
    """Conversation history message."""
    id: Optional[str] = None
    learner_id: str
    session_id: str
    role: str  # user, assistant
    message: str
    intent: Optional[str] = None
    created_at: Optional[datetime] = None
