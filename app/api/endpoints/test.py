from fastapi import APIRouter, Depends, HTTPException, Body
from typing import List
from bson import ObjectId
from ...db.mongodb import get_database
from ...models.session import UserSession, TopicStat
from ...models.question import Question
from ...services.adaptive_engine import AdaptiveEngine
from ...services.gemini_service import GeminiService

router = APIRouter(prefix="/test", tags=["Testing Engine"])

@router.post("/start-test")
async def start_test(user_id: str, db=Depends(get_database)):
    """
    Initializes a new diagnostic session and returns the first adaptive question.
    """
    # 1. Create and insert UserSession
    new_session = UserSession(user_id=user_id)
    session_dict = new_session.dict(by_alias=True, exclude_none=True)
    result = await db.sessions.insert_one(session_dict)
    session_id = str(result.inserted_id)
    
    # 2. Fetch first adaptive question (ability = 0.5)
    question_data = await AdaptiveEngine.select_next_question(
        ability=new_session.current_ability,
        last_difficulty=None,
        attempted_ids=[],
        db=db
    )
    
    if not question_data:
        raise HTTPException(status_code=404, detail="No questions available to start the test")
    
    q_id = str(question_data["_id"])
    
    # 3. Update session with first question
    await db.sessions.update_one(
        {"_id": ObjectId(session_id)},
        {"$push": {"attempted_questions": q_id},
         "$set": {"last_difficulty_served": question_data["difficulty"]}}
    )
    
    # 4. Return formatted response
    return {
        "session_id": session_id,
        "question": {
            "id": q_id,
            "text": question_data["question_text"],
            "options": question_data["options"],
            "difficulty": question_data["difficulty"],
            "topic": question_data["topic"]
        }
    }

@router.get("/next-question/{session_id}")
async def get_next_question(session_id: str, db=Depends(get_database)):
    """
    Fetches the next adaptive question based on current session state.
    """
    try:
        obj_id = ObjectId(session_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid session ID")

    session_data = await db.sessions.find_one({"_id": obj_id})
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found")

    # Transform Mongo _id to string id for Pydantic
    session_data["id"] = str(session_data["_id"])
    del session_data["_id"]

    session = UserSession(**session_data)

    if session.finished:
        raise HTTPException(status_code=400, detail="Test session already finished")

    if len(session.attempted_questions) >= session.max_questions:
        # Auto-finish if limit reached
        await db.sessions.update_one({"_id": obj_id}, {"$set": {"finished": True}})
        return {"message": "Test finished", "finished": True}

    # Fetch next question
    question_data = await AdaptiveEngine.select_next_question(
        ability=session.current_ability,
        last_difficulty=session.last_difficulty_served,
        attempted_ids=session.attempted_questions,
        db=db
    )

    if not question_data:
        # No more questions available in DB
        await db.sessions.update_one({"_id": obj_id}, {"$set": {"finished": True}})
        return {"message": "All available questions exhausted", "finished": True}

    q_id = str(question_data["_id"])
    
    # Update last difficulty served
    await db.sessions.update_one(
        {"_id": obj_id}, 
        {"$set": {"last_difficulty_served": question_data["difficulty"]}}
    )

    # Return unified structure
    return {
        "session_id": session_id,
        "question": {
            "id": q_id,
            "text": question_data["question_text"],
            "options": question_data["options"],
            "difficulty": question_data["difficulty"],
            "topic": question_data["topic"]
        }
    }

@router.post("/submit-answer/{session_id}")
async def submit_answer(
    session_id: str, 
    question_id: str, 
    answer: str, 
    db=Depends(get_database)
):
    """
    Processes a user's answer and updates the adaptive engine state.
    """
    try:
        s_id = ObjectId(session_id)
        q_id = ObjectId(question_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ID format")

    session_data = await db.sessions.find_one({"_id": s_id})
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Transform Mongo _id to string id for Pydantic
    session_data["id"] = str(session_data["_id"])
    del session_data["_id"]

    session = UserSession(**session_data)
    
    if session.finished:
        raise HTTPException(status_code=400, detail="Test already finished")
    
    if question_id in session.attempted_questions:
        raise HTTPException(status_code=400, detail="Question already answered")

    question_data = await db.questions.find_one({"_id": q_id})
    if not question_data:
        raise HTTPException(status_code=404, detail="Question not found")

    # Determine correctness
    # If the user provides A, B, C, D, map to options
    letter_to_index = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4}
    user_answer = answer.strip().upper()
    
    actual_answer = answer
    if user_answer in letter_to_index:
        idx = letter_to_index[user_answer]
        if idx < len(question_data["options"]):
            actual_answer = question_data["options"][idx]

    is_correct = (actual_answer.strip().lower() == question_data["correct_answer"].strip().lower())
    result_val = 1 if is_correct else 0
    
    # Update Ability
    new_ability = AdaptiveEngine.calculate_new_ability(
        current_ability=session.current_ability,
        difficulty=question_data["difficulty"],
        result=result_val
    )
    
    # Update Stats
    topic = question_data["topic"]
    if topic not in session.topic_stats:
        session.topic_stats[topic] = TopicStat()
    
    session.topic_stats[topic].total += 1
    if is_correct:
        session.topic_stats[topic].correct += 1
        session.correct_count += 1
    else:
        session.incorrect_count += 1
        
    session.attempted_questions.append(question_id)
    session.ability_history.append(new_ability)
    session.difficulty_history.append(question_data["difficulty"])
    session.current_ability = new_ability
    session.max_difficulty_attempted = max(session.max_difficulty_attempted, question_data["difficulty"])
    session.ability_confidence = len(session.attempted_questions) / session.max_questions
    
    # Check if this was the last question
    if len(session.attempted_questions) >= session.max_questions:
        session.finished = True

    # Save to DB
    update_data = session.dict(by_alias=True, exclude={"id"})
    await db.sessions.update_one({"_id": s_id}, {"$set": update_data})

    return {
        "correct": is_correct,
        "new_ability": new_ability,
        "finished": session.finished
    }

@router.get("/session-summary/{session_id}")
async def get_session_summary(session_id: str, db=Depends(get_database)):
    """
    Retrieves detailed diagnostic metrics for a session.
    """
    try:
        obj_id = ObjectId(session_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid session ID")

    session_data = await db.sessions.find_one({"_id": obj_id})
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Transform Mongo _id to string id for Pydantic
    session_data["id"] = str(session_data["_id"])
    del session_data["_id"]

    session = UserSession(**session_data)
    
    total_answered = len(session.attempted_questions)
    accuracy_rate = (session.correct_count / total_answered * 100) if total_answered > 0 else 0
    
    # Calculate weakest/strongest
    topic_accuracies = []
    for topic, stats in session.topic_stats.items():
        acc = (stats.correct / stats.total)
        topic_accuracies.append((topic, acc))
    
    topic_accuracies.sort(key=lambda x: x[1])
    weakest = [t[0] for t in topic_accuracies[:2]]
    strongest = [t[0] for t in topic_accuracies[-2:]][::-1]

    # Trend description
    trend = "Improving" if len(session.ability_history) > 1 and session.ability_history[-1] > session.ability_history[0] else "Variable"
    if len(session.ability_history) > 1 and session.ability_history[-1] < session.ability_history[0]:
        trend = "Declining"

    return {
        "final_ability": session.current_ability,
        "ability_confidence": session.ability_confidence,
        "accuracy_rate": accuracy_rate,
        "weakest_topics": weakest,
        "strongest_topics": strongest,
        "difficulty_trend": trend,
        "max_difficulty_attempted": session.max_difficulty_attempted,
        "total_questions": total_answered,
        "finished": session.finished
    }

@router.post("/generate-insights/{session_id}")
async def generate_insights(session_id: str, db=Depends(get_database)):
    """
    Uses AI to generate a personalized study plan based on summary.
    """
    summary = await get_session_summary(session_id, db)
    
    if summary.get("total_questions", 0) < 3:
        raise HTTPException(status_code=400, detail="Not enough data for AI insights. Please answer at least 3 questions.")

    insights = await GeminiService.generate_study_plan(summary)
    return {"insights": insights}
