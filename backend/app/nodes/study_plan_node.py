"""Study plan node - creates personalized study plans."""
from app.nodes.start_node import GraphState
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.llm import get_llm
from app.database import db
from datetime import datetime, timedelta
import json
import uuid


async def study_plan_node(state: GraphState) -> GraphState:
    """
    Study plan node - creates personalized study plans.
    
    Collects:
    - Learner name
    - Subject/skill
    - Target exam or goal
    - Daily time availability
    - Deadline (if any)
    
    Generates a realistic, time-bound study plan.
    """
    
    llm = get_llm(temperature=0.7)
    
    context = state.get("context", {})
    profile = state.get("learner_profile", {})
    messages = state["messages"]
    user_message = messages[-1]["content"]
    
    # Check if we have all required information
    required_fields = ["name", "subject", "goal", "daily_time"]
    missing_fields = [field for field in required_fields if not context.get(field) and not profile.get(field)]
    
    # If we have missing fields, ask for them one at a time
    if missing_fields:
        field = missing_fields[0]
        
        questions = {
            "name": "Hi! I'm excited to help you create a personalized study plan! 😊 What should I call you?",
            "subject": f"Great to meet you, {context.get('name', 'there')}! What subject or skill would you like to focus on? (e.g., Mathematics, Python Programming, IELTS preparation)",
            "goal": f"Awesome! What's your main goal with {context.get('subject', 'this')}? (e.g., preparing for JEE Advanced, learning web development, improving English speaking)",
            "daily_time": "How much time can you dedicate to studying each day? (e.g., 2 hours, 90 minutes)"
        }
        
        # Try to extract information from the current message
        extraction_prompt = f"""Extract the {field} from the user's message: "{user_message}"
        
If the information is present, respond with just the extracted value.
If not present, respond with "NOT_FOUND"."""

        extraction_messages = [
            SystemMessage(content=extraction_prompt),
            HumanMessage(content="Please extract the information requested.")
        ]
        
        extraction_response = await llm.ainvoke(extraction_messages)
        extracted_value = extraction_response.content.strip()
        
        if extracted_value != "NOT_FOUND":
            # Store the extracted information
            if field == "daily_time":
                # Convert time to minutes
                time_str = extracted_value.lower()
                if "hour" in time_str:
                    hours = float(''.join(filter(str.isdigit, time_str.split("hour")[0])))
                    context[field] = int(hours * 60)
                elif "minute" in time_str:
                    context[field] = int(''.join(filter(str.isdigit, time_str)))
                else:
                    # Try to parse as number and assume hours
                    try:
                        hours = float(''.join(filter(str.isdigit, time_str)))
                        context[field] = int(hours * 60)
                    except:
                        context[field] = 120  # Default 2 hours
            else:
                context[field] = extracted_value
            
            # Move to next field if exists
            missing_fields.remove(field)
            if missing_fields:
                state["response"] = questions[missing_fields[0]]
                state["context"] = context
                return state
        else:
            # Ask for the missing field
            state["response"] = questions[field]
            state["context"] = context
            return state
    
    # Ask for optional deadline if not provided
    if not context.get("deadline"):
        deadline_prompt = f"""Check if the user mentioned a deadline in this message: "{user_message}"
        
If yes, extract the deadline date. If no, respond with "NO_DEADLINE"."""
        
        deadline_messages = [
            SystemMessage(content=deadline_prompt),
            HumanMessage(content="Please check for the deadline as requested.")
        ]
        deadline_response = await llm.ainvoke(deadline_messages)
        deadline_value = deadline_response.content.strip()
        
        if deadline_value == "NO_DEADLINE" and not context.get("deadline_asked"):
            context["deadline_asked"] = True
            state["response"] = "Do you have a specific deadline or target date? (You can say 'no' if you don't have one)"
            state["context"] = context
            return state
        elif deadline_value != "NO_DEADLINE":
            context["deadline"] = deadline_value
    
    # All information collected - generate study plan
    name = context.get("name", profile.get("name", "Student"))
    subject = context.get("subject", "")
    goal = context.get("goal", "")
    daily_time = context.get("daily_time", 120)  # minutes
    deadline = context.get("deadline", "")
    
    # Generate study plan using LLM
    plan_prompt = f"""Create a personalized study plan with the following details:

Student Name: {name}
Subject: {subject}
Goal: {goal}
Daily Time Available: {daily_time} minutes
Deadline: {deadline if deadline else "No specific deadline"}

Create a realistic, actionable study plan broken down into:
1. Weekly milestones (4-8 weeks)
2. Daily topics and activities
3. Time allocation for each activity
4. Recommended resources

Format the response as a JSON object with this structure:
{{
    "duration_weeks": <number of weeks>,
    "weekly_goals": [
        {{
            "week": 1,
            "goal": "Week goal description",
            "topics": ["topic1", "topic2"]
        }}
    ],
    "daily_schedule": [
        {{
            "day": 1,
            "topic": "Topic name",
            "subtopics": ["subtopic1", "subtopic2"],
            "time_allocation": 120,
            "activities": ["Read chapter 1", "Solve 10 problems"],
            "resources": ["Textbook chapter 1", "Practice workbook"]
        }}
    ]
}}

Respond with ONLY the JSON, no additional text."""

    plan_messages = [
        SystemMessage(content=plan_prompt),
        HumanMessage(content="Please generate the study plan JSON.")
    ]
    plan_response = await llm.ainvoke(plan_messages)
    
    try:
        plan_data = json.loads(plan_response.content)
    except:
        # Fallback plan
        plan_data = {
            "duration_weeks": 4,
            "weekly_goals": [
                {"week": 1, "goal": f"Introduction to {subject}", "topics": ["Basics", "Fundamentals"]}
            ],
            "daily_schedule": [
                {
                    "day": 1,
                    "topic": f"Getting started with {subject}",
                    "subtopics": ["Overview", "Key concepts"],
                    "time_allocation": daily_time,
                    "activities": ["Study core concepts", "Practice exercises"],
                    "resources": ["Online tutorials", "Practice problems"]
                }
            ]
        }
    
    # Save study plan to database
    learner_id = state.get("learner_id")
    if not learner_id:
        # Create new learner profile
        learner_id = str(uuid.uuid4())
        profile_data = {
            "id": learner_id,
            "name": name,
            "subjects": [subject],
            "goals": {"current_goal": goal},
            "daily_time_available": daily_time,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        await db.create_learner_profile(profile_data)
        state["learner_id"] = learner_id
        state["learner_profile"] = profile_data
    
    # Save study plan
    study_plan_data = {
        "id": str(uuid.uuid4()),
        "learner_id": learner_id,
        "subject": subject,
        "goal": goal,
        "deadline": deadline if deadline else None,
        "plan_data": plan_data,
        "status": "active",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    saved_plan = await db.create_study_plan(study_plan_data)
    state["study_plan"] = saved_plan
    
    # Generate friendly response
    response = f"""Perfect! I've created a personalized {plan_data['duration_weeks']}-week study plan for you, {name}! 🎯

**Your Goal:** {goal}
**Subject:** {subject}
**Daily Time:** {daily_time} minutes

Here's your plan overview:

"""
    
    for week_goal in plan_data["weekly_goals"][:4]:  # Show first 4 weeks
        response += f"**Week {week_goal['week']}:** {week_goal['goal']}\n"
        response += f"  Topics: {', '.join(week_goal['topics'])}\n\n"
    
    response += f"""
Your detailed daily schedule is ready! I'll guide you through each day and adjust based on your progress.

**Today's focus:** {plan_data['daily_schedule'][0]['topic']}

Would you like to:
1. Start with today's lesson
2. Get resource recommendations
3. See your full weekly schedule

What would you prefer? 😊"""

    state["response"] = response
    state["context"] = context
    
    return state
