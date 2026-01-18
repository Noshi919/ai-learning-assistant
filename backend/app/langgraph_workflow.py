"""LangGraph workflow orchestrator."""
from langgraph.graph import StateGraph, END
from app.nodes.start_node import GraphState, start_node
from app.nodes.intent_router import intent_router_node, route_to_node
from app.nodes.study_plan_node import study_plan_node
from app.nodes.content_recommendation_node import content_recommendation_node
from app.nodes.doubt_solver_node import doubt_solver_node
from app.nodes.assessment_node import assessment_node
from app.nodes.progress_tracker_node import progress_tracker_node
from app.nodes.motivation_node import motivation_node
from app.database import db
from datetime import datetime


def create_workflow():
    """Create and configure the LangGraph workflow."""
    
    # Create the state graph
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("start", start_node)
    workflow.add_node("intent_router", intent_router_node)
    workflow.add_node("study_plan_node", study_plan_node)
    workflow.add_node("content_recommendation_node", content_recommendation_node)
    workflow.add_node("doubt_solver_node", doubt_solver_node)
    workflow.add_node("assessment_node", assessment_node)
    workflow.add_node("progress_tracker_node", progress_tracker_node)
    workflow.add_node("motivation_node", motivation_node)
    
    # Set entry point
    workflow.set_entry_point("start")
    
    # Add edges
    workflow.add_edge("start", "intent_router")
    
    # Add conditional routing from intent_router
    workflow.add_conditional_edges(
        "intent_router",
        route_to_node,
        {
            "study_plan_node": "study_plan_node",
            "content_recommendation_node": "content_recommendation_node",
            "doubt_solver_node": "doubt_solver_node",
            "assessment_node": "assessment_node",
            "progress_tracker_node": "progress_tracker_node",
            "motivation_node": "motivation_node"
        }
    )
    
    # All end nodes go to END
    workflow.add_edge("study_plan_node", END)
    workflow.add_edge("content_recommendation_node", END)
    workflow.add_edge("doubt_solver_node", END)
    workflow.add_edge("assessment_node", END)
    workflow.add_edge("progress_tracker_node", END)
    workflow.add_edge("motivation_node", END)
    
    # Compile the workflow
    app = workflow.compile()
    
    return app


async def process_message(message: str, session_id: str, learner_id: str = None) -> dict:
    """
    Process a user message through the LangGraph workflow.
    
    Args:
        message: User message
        session_id: Session identifier
        learner_id: Optional learner ID
    
    Returns:
        dict with response and metadata
    """
    
    # Create workflow
    app = create_workflow()
    
    # Load conversation history
    history = await db.get_conversation_history(session_id, limit=10)
    
    # Build messages list
    messages = []
    for msg in history:
        messages.append({
            "role": msg.get("role", "user"),
            "content": msg.get("message", "")
        })
    
    # Add current message
    messages.append({
        "role": "user",
        "content": message
    })
    
    # Initialize state
    initial_state = {
        "messages": messages,
        "learner_id": learner_id or "",
        "session_id": session_id,
        "intent": "",
        "context": {},
        "response": "",
        "learner_profile": {},
        "study_plan": {}
    }
    
    # Run workflow
    # Save user message to conversation history
    if learner_id:
        await db.save_conversation_message({
            "learner_id": learner_id,
            "session_id": session_id,
            "role": "user",
            "message": message,
            "created_at": datetime.now().isoformat()
        })

    result = await app.ainvoke(initial_state)
    
    # Save assistant response to conversation history
    if result.get("learner_id"):
        await db.save_conversation_message({
            "learner_id": result["learner_id"],
            "session_id": session_id,
            "role": "assistant",
            "message": result.get("response", ""),
            "intent": result.get("intent"),
            "created_at": datetime.now().isoformat()
        })
    
    return {
        "response": result.get("response", "I'm not sure how to help with that. Could you rephrase?"),
        "intent": result.get("intent"),
        "session_id": session_id,
        "learner_id": result.get("learner_id"),
        "metadata": {
            "has_study_plan": bool(result.get("study_plan")),
            "has_profile": bool(result.get("learner_profile"))
        }
    }
