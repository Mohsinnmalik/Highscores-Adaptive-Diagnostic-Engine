from pydantic import BaseModel, Field
from typing import List, Optional

class Question(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    question_text: str
    options: List[str]
    correct_answer: str
    difficulty: float = Field(..., ge=0.1, le=1.0)
    topic: str
    tags: List[str]

    class Config:
        allow_population_by_field_name = True
        schema_extra = {
            "example": {
                "question_text": "What is the capital of France?",
                "options": ["Paris", "London", "Berlin", "Madrid"],
                "correct_answer": "Paris",
                "difficulty": 0.3,
                "topic": "Geography",
                "tags": ["Europe", "Capitals"]
            }
        }
