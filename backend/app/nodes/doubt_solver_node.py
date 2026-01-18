"""Doubt solver node - AI tutor for questions and explanations."""
from app.nodes.start_node import GraphState
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.llm import get_llm
from app.database import db
from datetime import datetime
import uuid


async def doubt_solver_node(state: GraphState) -> GraphState:
    """
    Doubt solver node - provides step-by-step explanations.
    
    Features:
    - Simple language explanations
    - Step-by-step breakdowns
    - Examples and analogies
    - Follow-up questions to verify understanding
    """
    

    llm = get_llm(temperature=0.7)
    user_message = state["messages"][-1]["content"]
    profile = state.get("learner_profile", {})
    study_plan = state.get("study_plan", {})
    context = state.get("context", {})

    # Demo mode: return a mock response if llm is None
    if llm is None:
        explanation = (
            f"**[Demo Mode]**\n\n"
            f"Hi {profile.get('name', 'Student')}! This is a demo response.\n\n"
            f"You asked: _{user_message}_\n\n"
            "Here's how I would explain this if the AI model was enabled:\n\n"
            "1. **Start Simple:** [Basic explanation here]\n"
            "2. **Break Down Steps:** [Step-by-step breakdown]\n"
            "3. **Use Examples:** [Example or analogy]\n"
            "4. **Visual Descriptions:** [Describe visuals if needed]\n"
            "5. **Check Understanding:** What do you think so far?\n\n"
            "---\nThis is a mock response. Enable an API key and turn off demo mode for real answers."
        )
    else:
        # Build conversation context
        conversation_history = []
        for msg in state["messages"][-5:]:  # Last 5 messages for context
            if msg["role"] == "user":
                conversation_history.append(f"Student: {msg['content']}")
            else:
                conversation_history.append(f"Tutor: {msg.get('content', '')}")

        history_text = "\n".join(conversation_history) if conversation_history else "No prior context"

        # Create tutor prompt
        tutor_prompt = f"""You are an expert AI tutor who excels at explaining concepts clearly and patiently.

Student Profile:
- Name: {profile.get('name', 'Student')}
- Current Subject: {study_plan.get('subject', 'General')}
- Learning Goal: {study_plan.get('goal', 'Understanding concepts')}

Recent Conversation:
{history_text}

Current Question: {user_message}

Provide a clear, step-by-step explanation following these principles:

1. **Start Simple**: Begin with the basic concept in simple language
2. **Break Down Steps**: If it's a problem, show each step clearly
3. **Use Examples**: Provide relatable examples or analogies
4. **Visual Descriptions**: Describe diagrams or visual concepts when helpful
5. **Check Understanding**: End with a follow-up question to verify understanding

Keep your tone:
    - Encouraging and supportive
    - Patient and non-judgmental
    - Clear and concise
    - Enthusiastic about the subject

Format your response with clear sections and use markdown for better readability."""

        messages = [
            SystemMessage(content=tutor_prompt),
            HumanMessage(content="Please provide the concept explanation based on the details above.")
        ]
        response = await llm.ainvoke(messages)
        explanation = response.content
    
    # Log the doubt resolution
    learner_id = state.get("learner_id")
    if learner_id:
        await db.log_progress({
            "learner_id": learner_id,
            "study_plan_id": study_plan.get("id") if study_plan else None,
            "topic": "Doubt Solving",
            "time_spent": 0,  # Could track actual time
            "completion_status": "completed",
            "notes": f"Question: {user_message[:100]}...",
            "logged_at": datetime.now().isoformat()
        })
    
    state["response"] = explanation
    
    return state
