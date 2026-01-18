"""Assessment node - generates and evaluates quizzes."""
from app.nodes.start_node import GraphState
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.llm import get_llm
from app.database import db
from datetime import datetime
import json
import uuid


async def assessment_node(state: GraphState) -> GraphState:
    """
    Assessment node - generates adaptive quizzes.
    
    Features:
    - Adaptive difficulty based on performance
    - Immediate feedback
    - Weak area identification
    - Progress tracking
    """
    
    llm = get_llm(temperature=0.7)
    
    user_message = state["messages"][-1]["content"]
    profile = state.get("learner_profile", {})
    study_plan = state.get("study_plan", {})
    context = state.get("context", {})
    learner_id = state.get("learner_id", "")
    
    # Determine current topic and difficulty
    topic = context.get("quiz_topic", study_plan.get("subject", "General Knowledge"))
    
    # Get performance level to adjust difficulty
    difficulty = "medium"
    if learner_id:
        assessments = await db.get_assessment_results(learner_id, limit=3)
        if assessments:
            recent_accuracy = sum(a.get("accuracy", 0) for a in assessments) / len(assessments)
            if recent_accuracy > 0.85:
                difficulty = "hard"
            elif recent_accuracy < 0.5:
                difficulty = "easy"
    
    # Check if we're in quiz mode
    if not context.get("quiz_active"):
        # Generate new quiz
        quiz_prompt = f"""Create a quiz with 5 multiple-choice questions on: {topic}

Difficulty Level: {difficulty}
Student Level: Based on study plan for {study_plan.get('subject', 'general learning')}

Requirements:
- 5 questions
- 4 options each (A, B, C, D)
- Clear, unambiguous questions
- One correct answer per question
- Include explanation for each correct answer

Format as JSON:
{{
    "questions": [
        {{
            "question": "Question text?",
            "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
            "correct_answer": 0,
            "explanation": "Why this answer is correct"
        }}
    ]
}}

Respond with ONLY the JSON."""

        messages = [
            SystemMessage(content=quiz_prompt),
            HumanMessage(content="Please generate the JSON quiz data.")
        ]
        response = await llm.ainvoke(messages)
        
        try:
            quiz_data = json.loads(response.content)
            questions = quiz_data.get("questions", [])
        except:
            # Fallback quiz
            questions = [
                {
                    "question": f"Which of the following is a key concept in {topic}?",
                    "options": ["A) Concept 1", "B) Concept 2", "C) Concept 3", "D) Concept 4"],
                    "correct_answer": 0,
                    "explanation": "This is a fundamental concept."
                }
            ]
        
        # Store quiz in context
        context["quiz_active"] = True
        context["quiz_questions"] = questions
        context["quiz_answers"] = []
        context["current_question"] = 0
        context["quiz_topic"] = topic
        
        # Present first question
        q = questions[0]
        response_text = f"""Great! Let's test your knowledge on **{topic}** 📝

I've prepared 5 questions for you. Take your time and do your best!

**Question 1/5:**
{q['question']}

{chr(10).join(q['options'])}

Reply with your answer (A, B, C, or D)."""
        
        state["response"] = response_text
        state["context"] = context
        
        return state
    
    # We're in quiz mode - process answer
    questions = context.get("quiz_questions", [])
    current_q_idx = context.get("current_question", 0)
    answers = context.get("quiz_answers", [])
    
    # Extract user's answer
    user_answer = user_message.strip().upper()
    answer_map = {"A": 0, "B": 1, "C": 2, "D": 3}
    
    if user_answer in answer_map:
        # Store answer
        answers.append(answer_map[user_answer])
        context["quiz_answers"] = answers
        
        # Check if more questions remain
        if current_q_idx + 1 < len(questions):
            # Move to next question
            context["current_question"] = current_q_idx + 1
            next_q = questions[current_q_idx + 1]
            
            # Provide feedback on current answer
            current_q = questions[current_q_idx]
            is_correct = answer_map[user_answer] == current_q["correct_answer"]
            feedback = "✅ Correct!" if is_correct else f"❌ Not quite. The correct answer was {list(answer_map.keys())[current_q['correct_answer']]}"
            
            response_text = f"""{feedback}

**Question {current_q_idx + 2}/5:**
{next_q['question']}

{chr(10).join(next_q['options'])}

Reply with your answer (A, B, C, or D)."""
            
            state["response"] = response_text
            state["context"] = context
            
            return state
        else:
            # Quiz complete - calculate results
            correct_count = sum(1 for i, ans in enumerate(answers) if ans == questions[i]["correct_answer"])
            accuracy = correct_count / len(questions)
            score = (correct_count / len(questions)) * 100
            
            # Identify weak areas
            weak_areas = []
            for i, ans in enumerate(answers):
                if ans != questions[i]["correct_answer"]:
                    weak_areas.append(questions[i]["question"][:50])
            
            # Save assessment result
            if learner_id:
                result_data = {
                    "learner_id": learner_id,
                    "study_plan_id": study_plan.get("id") if study_plan else None,
                    "topic": topic,
                    "questions": questions,
                    "answers": answers,
                    "score": score,
                    "accuracy": accuracy,
                    "weak_areas": weak_areas,
                    "completed_at": datetime.now().isoformat()
                }
                await db.save_assessment_result(result_data)
            
            # Generate summary
            performance_emoji = "🌟" if accuracy >= 0.8 else "👍" if accuracy >= 0.6 else "💪"
            
            response_text = f"""Quiz Complete! {performance_emoji}

**Your Results:**
- Score: {score:.1f}%
- Correct Answers: {correct_count}/{len(questions)}
- Accuracy: {accuracy*100:.1f}%

"""
            
            if accuracy >= 0.8:
                response_text += "Excellent work! You've mastered this topic! 🎉\n\n"
            elif accuracy >= 0.6:
                response_text += "Good job! You're making solid progress! 👏\n\n"
            else:
                response_text += "Keep practicing! Every mistake is a learning opportunity! 💪\n\n"
            
            if weak_areas:
                response_text += "**Areas to review:**\n"
                for area in weak_areas[:3]:
                    response_text += f"- {area}...\n"
                response_text += "\nWould you like me to explain any of these topics?\n"
            
            response_text += "\nWhat would you like to do next?\n1. Take another quiz\n2. Review study materials\n3. Continue with study plan"
            
            # Reset quiz context
            context["quiz_active"] = False
            context["quiz_questions"] = []
            context["quiz_answers"] = []
            context["current_question"] = 0
            
            state["response"] = response_text
            state["context"] = context
            
            return state
    else:
        # Invalid answer format
        state["response"] = "Please reply with A, B, C, or D for your answer. 😊"
        state["context"] = context
        return state
