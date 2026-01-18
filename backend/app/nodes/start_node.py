"""Start node - receives learner message and initializes session."""
from typing import TypedDict, List, Dict, Any
from datetime import datetime


class GraphState(TypedDict):
    """State object for the LangGraph workflow."""
    messages: List[Dict[str, str]]
    learner_id: str
    session_id: str
    intent: str
    context: Dict[str, Any]
    response: str
    learner_profile: Dict[str, Any]
    study_plan: Dict[str, Any]


async def start_node(state: GraphState) -> GraphState:
    """
    Start node - receives learner message and stores context.
    
    This node:
    1. Receives the initial message
    2. Loads session context if available
    3. Forwards to intent router
    """
    from app.database import db
    
    # Get the last user message
    user_message = state["messages"][-1] if state["messages"] else {"role": "user", "content": ""}
    
    # Save conversation message to database
    if state.get("learner_id"):
        await db.save_conversation_message({
            "learner_id": state["learner_id"],
            "session_id": state["session_id"],
            "role": user_message["role"],
            "message": user_message["content"],
            "created_at": datetime.now().isoformat()
        })
    
    # Load learner profile if available
    if state.get("learner_id") and not state.get("learner_profile"):
        profile = await db.get_learner_profile(state["learner_id"])
        if profile:
            state["learner_profile"] = profile
    
    # Load active study plan if available
    if state.get("learner_id") and not state.get("study_plan"):
        plan = await db.get_active_study_plan(state["learner_id"])
        if plan:
            state["study_plan"] = plan
    
    # Initialize context if not present
    if not state.get("context"):
        state["context"] = {}
    
    return state
