"""Progress tracker node - analyzes and reports learning progress."""
from app.nodes.start_node import GraphState
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.llm import get_llm
from app.database import db
from datetime import datetime, timedelta


async def progress_tracker_node(state: GraphState) -> GraphState:
    """
    Progress tracker node - tracks and analyzes learning progress.
    
    Tracks:
    - Topics completed
    - Accuracy and speed
    - Consistency
    
    Provides:
    - Performance insights
    - Strengths and weaknesses
    - Improvement suggestions
    """
    
    llm = get_llm(temperature=0.7)
    
    learner_id = state.get("learner_id")
    profile = state.get("learner_profile", {})
    study_plan = state.get("study_plan", {})
    
    if not learner_id:
        state["response"] = "I'd love to track your progress! Let's first create your study plan. What subject would you like to focus on?"
        return state
    
    # Fetch progress data
    progress_logs = await db.get_progress_logs(learner_id, limit=30)
    assessments = await db.get_assessment_results(learner_id, limit=10)
    
    # Calculate statistics
    total_time_spent = sum(log.get("time_spent", 0) for log in progress_logs)
    topics_completed = len(set(log.get("topic") for log in progress_logs if log.get("completion_status") == "completed"))
    
    # Calculate average accuracy from assessments
    avg_accuracy = 0
    if assessments:
        avg_accuracy = sum(a.get("accuracy", 0) for a in assessments) / len(assessments)
    
    # Identify strengths and weaknesses
    topic_performance = {}
    for assessment in assessments:
        topic = assessment.get("topic", "Unknown")
        accuracy = assessment.get("accuracy", 0)
        if topic not in topic_performance:
            topic_performance[topic] = []
        topic_performance[topic].append(accuracy)
    
    strengths = []
    weaknesses = []
    for topic, accuracies in topic_performance.items():
        avg = sum(accuracies) / len(accuracies)
        if avg >= 0.8:
            strengths.append(f"{topic} ({avg*100:.0f}% accuracy)")
        elif avg < 0.6:
            weaknesses.append(f"{topic} ({avg*100:.0f}% accuracy)")
    
    # Calculate consistency (days active in last 7 days)
    recent_logs = [log for log in progress_logs if log.get("logged_at")]
    # Simplified - would calculate actual dates in production
    consistency_days = min(len(set(log.get("logged_at", "")[:10] for log in recent_logs[-7:])), 7)
    
    # Generate progress report using LLM
    report_prompt = f"""Generate a personalized progress report for the student:

Student Name: {profile.get('name', 'Student')}
Subject: {study_plan.get('subject', 'Various subjects')}
Goal: {study_plan.get('goal', 'General learning')}

**Statistics:**
- Total Study Time: {total_time_spent} minutes ({total_time_spent/60:.1f} hours)
- Topics Completed: {topics_completed}
- Average Quiz Accuracy: {avg_accuracy*100:.1f}%
- Consistency: {consistency_days}/7 days active this week

**Strengths:**
{chr(10).join(f"- {s}" for s in strengths) if strengths else "- Still building performance history"}

**Areas for Improvement:**
{chr(10).join(f"- {w}" for w in weaknesses) if weaknesses else "- Keep up the great work!"}

Create an encouraging, insightful progress report that:
1. Celebrates achievements
2. Identifies patterns and trends
3. Provides specific, actionable improvement suggestions
4. Sets motivation for continued learning
5. Recommends next steps

Format with clear sections using markdown. Keep it positive and motivating!"""

    messages = [
        SystemMessage(content=report_prompt),
        HumanMessage(content="Please generate the progress report based on the statistics provided.")
    ]
    response = await llm.ainvoke(messages)
    
    state["response"] = response.content
    
    return state
