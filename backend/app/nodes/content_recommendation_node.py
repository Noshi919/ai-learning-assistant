"""Content recommendation node - suggests learning resources."""
from app.nodes.start_node import GraphState
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.llm import get_llm
from app.database import db
from datetime import datetime
import uuid


async def content_recommendation_node(state: GraphState) -> GraphState:
    """
    Content recommendation node - recommends adaptive learning content.
    
    Provides:
    - Video suggestions
    - Notes/summaries
    - Practice questions
    
    Adapts based on:
    - Learner level
    - Past performance
    - Current topic in study plan
    """
    
    llm = get_llm(temperature=0.7)
    
    user_message = state["messages"][-1]["content"]
    profile = state.get("learner_profile", {})
    study_plan = state.get("study_plan", {})
    learner_id = state.get("learner_id", "")
    
    # Get learner's performance history to adapt difficulty
    performance_level = "beginner"  # Default
    if learner_id:
        assessments = await db.get_assessment_results(learner_id, limit=5)
        if assessments:
            avg_accuracy = sum(a.get("accuracy", 0) for a in assessments) / len(assessments)
            if avg_accuracy > 0.8:
                performance_level = "advanced"
            elif avg_accuracy > 0.6:
                performance_level = "intermediate"
    
    # Determine current topic
    current_topic = "general"
    if study_plan and study_plan.get("plan_data"):
        plan_data = study_plan["plan_data"]
        if plan_data.get("daily_schedule"):
            # Get today's topic (simplified - would track actual day in production)
            current_topic = plan_data["daily_schedule"][0]["topic"]
    
    # Generate content recommendations
    recommendation_prompt = f"""You are a learning resource recommender. Based on the following information, suggest learning resources:

User Message: {user_message}
Current Topic: {current_topic}
Performance Level: {performance_level}
Subject: {study_plan.get('subject', 'general')}

Provide recommendations in these categories:
1. Video Tutorials (3-5 suggestions)
2. Reading Materials/Notes (2-3 suggestions)
3. Practice Resources (2-3 suggestions)

For each resource:
- Provide a descriptive title
- Brief description (1 line)
- Estimated time
- Difficulty level
- Why it's recommended for this learner

Format as a friendly, encouraging message. Include actual resource suggestions (you can suggest popular platforms like Khan Academy, Coursera, YouTube channels, etc.).

Keep the tone supportive and motivating!"""

    messages = [
        SystemMessage(content=recommendation_prompt),
        HumanMessage(content="Please provide the content recommendations.")
    ]
    
    response = await llm.ainvoke(messages)
    recommendations = response.content
    
    # Log content interaction
    if learner_id:
        await db.log_content_interaction({
            "learner_id": learner_id,
            "content_type": "recommendation",
            "content_id": f"rec_{uuid.uuid4()}",
            "interaction_type": "received",
            "interacted_at": datetime.now().isoformat()
        })
    
    state["response"] = recommendations
    
    return state
