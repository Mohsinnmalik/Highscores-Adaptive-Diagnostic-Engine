from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class TopicStat(BaseModel):
    correct: int = 0
    total: int = 0

class UserSession(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    user_id: str
    current_ability: float = 0.5
    ability_history: List[float] = [0.5]
    difficulty_history: List[float] = []
    last_difficulty_served: Optional[float] = None
    max_difficulty_attempted: float = 0.0
    ability_confidence: float = 0.0
    topic_stats: Dict[str, TopicStat] = {}
    attempted_questions: List[str] = []
    correct_count: int = 0
    incorrect_count: int = 0
    max_questions: int = 10
    finished: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        schema_extra = {
            "example": {
                "user_id": "user123",
                "current_ability": 0.5,
                "finished": False
            }
        }
