from google import genai
from ..core.config import settings

class GeminiService:
    @staticmethod
    async def generate_study_plan(summary_data: dict) -> str:
        """
        Generates a personalized 3-step study plan using Gemini 2.0 Flash.
        """
        # Default fallback plan
        fallback_plan = (
            "1. Focus on Weakest Topics: Review the fundamental concepts in "
            f"{', '.join(summary_data['weakest_topics'][:1]) if summary_data['weakest_topics'] else 'your core subjects'}.\n"
            "2. Practice Medium Difficulty: Attempt 15-20 questions in the 0.4-0.6 range to stabilize your ability.\n"
            "3. Analyze Mistakes: Review all incorrect attempts and maintain a log of conceptual gaps."
        )

        if not settings.GEMINI_API_KEY:
            return fallback_plan

        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        prompt = f"""
        Analyze the following diagnostic test performance summary and provide a personalized 3-step study plan.
        
        Performance Summary:
        - Final Ability Score: {summary_data['final_ability']:.2f} (Scale: 0.1 to 1.0)
        - Ability Confidence: {summary_data['ability_confidence']:.2f}
        - Overall Accuracy: {summary_data['accuracy_rate']:.2f}%
        - Strongest Topics: {', '.join(summary_data['strongest_topics'])}
        - Weakest Topics: {', '.join(summary_data['weakest_topics'])}
        - Performance Ceiling (Max Difficulty Attempted): {summary_data['max_difficulty_attempted']:.2f}
        - Difficulty Trend: {summary_data['difficulty_trend']}
        
        The plan should be professional, actionable, and focus on bridging the gap between current ability and the performance ceiling.
        Return only a concise 3-step study plan.
        """

        try:
            # Use the latest gemini-2.0-flash model and async generation
            response = await client.aio.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt
            )
            return response.text if response.text else fallback_plan
        except Exception:
            # Return fallback plan on failure to ensure production stability
            return fallback_plan
