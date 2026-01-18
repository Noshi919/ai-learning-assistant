"""Intent router - classifies user intent and routes to appropriate node."""
from app.nodes.start_node import GraphState
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.llm import get_llm


async def intent_router_node(state: GraphState) -> GraphState:
    """
    Intent router node - classifies user intent.
    
    Classifies intent into:
    - study_plan: Creating or modifying study plans
    - content_recommendation: Requesting learning content
    - doubt_solving: Asking questions or doubts
    - progress_review: Checking progress and performance
    - assessment: Taking quizzes or tests
    - motivation: Seeking motivation or reminders
    """
    
    if settings.demo_mode:
        state["intent"] = "DOUBT_SOLVING"
        state["response"] = "Hello! I am in Demo Mode right now. Once you add your OpenAI and Supabase keys, I will be able to provide real AI-powered study assistance. For now, I can only give this demo response!"
        return state

    llm = get_llm(temperature=0)
    
    user_message = state["messages"][-1]["content"]
    
    system_prompt = """You are an intent classification assistant for an AI learning platform.
Classify the user's message into ONE of these categories:

1. STUDY_PLAN - User wants to:
   - Create a new study plan
   - Modify existing study schedule
   - Get help organizing their learning
   - Set learning goals or deadlines
   Keywords: plan, schedule, prepare, organize, goal, time, deadline

2. CONTENT_RECOMMENDATION - User wants to:
   - Get learning resources (videos, notes, articles)
   - Learn about a specific topic
   - Get explanations or tutorials
   Keywords: video, notes, explain, learn, teach, resource, material, tutorial

3. DOUBT_SOLVING - User has:
   - Questions about concepts
   - Specific doubts or confusion
   - Requests for clarification
   Keywords: why, how, what, explain, clarify, doubt, question, confused

4. PROGRESS_REVIEW - User wants to:
   - Check their progress
   - Review performance
   - See analytics or stats
   Keywords: progress, performance, report, stats, analytics, how am I doing

5. ASSESSMENT - User wants to:
   - Take a quiz or test
   - Practice questions
   - Self-assessment
   Keywords: test, quiz, practice, exercise, assessment, check my knowledge

6. MOTIVATION - User needs:
   - Motivation or encouragement
   - Reminders to study
   - Help staying consistent
   Keywords: motivate, remind, tired, lazy, stuck, encourage, help

Respond with ONLY the category name (e.g., "STUDY_PLAN", "DOUBT_SOLVING", etc.).
If unclear, default to DOUBT_SOLVING."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"User message: {user_message}")
    ]
    
    response = await llm.ainvoke(messages)
    intent = response.content.strip().upper()
    
    # Validate intent
    valid_intents = [
        "STUDY_PLAN",
        "CONTENT_RECOMMENDATION",
        "DOUBT_SOLVING",
        "PROGRESS_REVIEW",
        "ASSESSMENT",
        "MOTIVATION"
    ]
    
    if intent not in valid_intents:
        intent = "DOUBT_SOLVING"  # Default fallback
    
    state["intent"] = intent
    
    return state


def route_to_node(state: GraphState) -> str:
    """Route to the appropriate node based on intent."""
    intent = state.get("intent", "DOUBT_SOLVING")
    
    routing_map = {
        "STUDY_PLAN": "study_plan_node",
        "CONTENT_RECOMMENDATION": "content_recommendation_node",
        "DOUBT_SOLVING": "doubt_solver_node",
        "PROGRESS_REVIEW": "progress_tracker_node",
        "ASSESSMENT": "assessment_node",
        "MOTIVATION": "motivation_node"
    }
    
    return routing_map.get(intent, "doubt_solver_node")
