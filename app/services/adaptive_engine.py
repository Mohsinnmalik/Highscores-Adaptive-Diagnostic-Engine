import numpy as np
from typing import List, Optional, Tuple
from ..models.session import UserSession
from ..models.question import Question

class AdaptiveEngine:
    LEARNING_RATE = 0.15
    SMOOTHING_FACTOR = 0.7
    BASE_RANGE = 0.2
    VARIATION_PREFERENCE = 0.05

    @staticmethod
    def calculate_new_ability(current_ability: float, difficulty: float, result: int) -> float:
        """
        Calculates new ability using probabilistic IRT with smoothing.
        result: 1 for correct, 0 for incorrect
        """
        # IRT Expected Probability (Logistic Function)
        exp_prob = 1 / (1 + np.exp(-(current_ability - difficulty)))
        
        # Probabilistic Update
        updated_ability = current_ability + AdaptiveEngine.LEARNING_RATE * (result - exp_prob)
        
        # Ability Smoothing (preventing oscillations)
        new_ability = (AdaptiveEngine.SMOOTHING_FACTOR * current_ability) + \
                      ((1 - AdaptiveEngine.SMOOTHING_FACTOR) * updated_ability)
        
        # Clamp between 0.1 and 1.0
        return float(np.clip(new_ability, 0.1, 1.0))

    @staticmethod
    async def select_next_question(
        ability: float, 
        last_difficulty: Optional[float], 
        attempted_ids: List[str], 
        db
    ) -> Optional[dict]:
        """
        Selects next question based on ability, variation preference, and unattempted status.
        Uses iterative range expansion if no match found.
        """
        current_range = AdaptiveEngine.BASE_RANGE
        max_expansion = 1.0
        
        # Build query for unattempted questions
        query = {"_id": {"$nin": attempted_ids}}

        # Targeted search with variation preference first
        # We try to find something close to (ability ± VARIATION_PREFERENCE) 
        # but also within the broader BASE_RANGE
        
        while current_range <= max_expansion:
            min_diff = max(0.1, ability - current_range)
            max_diff = min(1.0, ability + current_range)
            
            # Additional constraint: Prefer difficulty similar to ability but slightly varied
            search_query = {
                **query,
                "difficulty": {"$gte": min_diff, "$lte": max_diff}
            }
            
            # Fetch candidates
            candidates = await db.questions.find(search_query).to_list(10)
            
            if candidates:
                # Sort by closest difficulty to ability, but avoid last_difficulty if possible
                candidates.sort(key=lambda x: abs(x["difficulty"] - ability))
                
                # Try to pick one that isn't exactly the same as last difficulty
                for cand in candidates:
                    if last_difficulty is None or abs(cand["difficulty"] - last_difficulty) > 0.01:
                        return cand
                
                # If all candidates are same difficulty as last, just return the closest one
                return candidates[0]

            # Expand range
            current_range += 0.1
            
        return None
