"""Motivation node - provides encouragement and reminders."""
from app.nodes.start_node import GraphState
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.llm import get_llm
from datetime import datetime


async def motivation_node(state: GraphState) -> GraphState:
    """
    Motivation node - provides motivational support.
    
    Features:
    - Daily goal setting
    - Encouraging messages
    - Study reminders
    - Celebrates achievements
    - Supportive, non-judgmental tone
    """
    
    llm = get_llm(temperature=0.8)
    
    user_message = state["messages"][-1]["content"]
    profile = state.get("learner_profile", {})
    study_plan = state.get("study_plan", {})
    
    name = profile.get("name", "friend")
    subject = study_plan.get("subject", "your studies")
    
    motivation_prompt = f"""You are a supportive, empathetic learning coach speaking to {name}.

Student's message: {user_message}
Subject: {subject}

Provide motivation and support that:
1. Acknowledges their feelings (tired, stuck, unmotivated, etc.)
2. Validates their experience
3. Provides gentle encouragement
4. Offers practical tips to regain motivation
5. Reminds them of their goals without pressure
6. Suggests small, manageable next steps
7. Celebrates any effort they've made

IMPORTANT Guidelines:
- Never be pushy or create pressure
- Don't use toxic positivity
- Be genuine and understanding
- Focus on progress, not perfection
- Offer specific, actionable suggestions
- Keep it conversational and friendly

If they need a reminder system, offer to help set daily goals.
If they're feeling overwhelmed, suggest breaking things down.
If they're tired, acknowledge rest is important.

Keep the tone warm, supportive, and genuinely caring."""

    messages = [
        SystemMessage(content=motivation_prompt),
        HumanMessage(content="Please provide the motivational support message.")
    ]
    response = await llm.ainvoke(messages)
    
    state["response"] = response.content
    
    return state
