import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "adaptive_diagnostic_engine")

questions = [
    # Topic: Arithmetic
    {"question_text": "What is the smallest prime number greater than 10?", "options": ["11", "13", "17", "19"], "correct_answer": "11", "difficulty": 0.2, "topic": "Arithmetic", "tags": ["Prime Numbers"]},
    {"question_text": "If x is an even integer, which of the following must be odd?", "options": ["x+2", "2x", "x^2", "x+1"], "correct_answer": "x+1", "difficulty": 0.3, "topic": "Arithmetic", "tags": ["Integers"]},
    {"question_text": "A dress is on sale for 20% off the original price of $80. What is the sale price?", "options": ["$60", "$64", "$68", "$72"], "correct_answer": "$64", "difficulty": 0.4, "topic": "Arithmetic", "tags": ["Percent"]},
    {"question_text": "What is the remainder when 2^10 is divided by 3?", "options": ["0", "1", "2", "3"], "correct_answer": "1", "difficulty": 0.7, "topic": "Arithmetic", "tags": ["Remainders", "Number Theory"]},
    {"question_text": "How many positive factors does 36 have?", "options": ["7", "8", "9", "10"], "correct_answer": "9", "difficulty": 0.5, "topic": "Arithmetic", "tags": ["Factors"]},

    # Topic: Algebra
    {"question_text": "If 3x + 5 = 20, what is the value of x?", "options": ["3", "5", "7", "15"], "correct_answer": "5", "difficulty": 0.2, "topic": "Algebra", "tags": ["Linear Equations"]},
    {"question_text": "Solve for x: x^2 - 5x + 6 = 0", "options": ["x=2, 3", "x=-2, -3", "x=1, 6", "x=-1, -6"], "correct_answer": "x=2, 3", "difficulty": 0.4, "topic": "Algebra", "tags": ["Quadratic Equations"]},
    {"question_text": "What is the slope of the line passing through (2, 3) and (5, 9)?", "options": ["1", "2", "3", "4"], "correct_answer": "2", "difficulty": 0.3, "topic": "Algebra", "tags": ["Geometry", "Lines"]},
    {"question_text": "If f(x) = 2x^2 - 3, what is f(-2)?", "options": ["1", "5", "7", "11"], "correct_answer": "5", "difficulty": 0.4, "topic": "Algebra", "tags": ["Functions"]},
    {"question_text": "Solve the inequality: 4x - 7 < 9", "options": ["x < 2", "x < 4", "x > 4", "x < 16"], "correct_answer": "x < 4", "difficulty": 0.3, "topic": "Algebra", "tags": ["Inequalities"]},

    # Topic: Geometry
    {"question_text": "What is the area of a circle with a radius of 5?", "options": ["10π", "20π", "25π", "50π"], "correct_answer": "25π", "difficulty": 0.3, "topic": "Geometry", "tags": ["Circles"]},
    {"question_text": "In a right triangle, if the legs are 3 and 4, what is the hypotenuse?", "options": ["5", "6", "7", "25"], "correct_answer": "5", "difficulty": 0.2, "topic": "Geometry", "tags": ["Pythagorean Theorem"]},
    {"question_text": "What is the sum of the interior angles of a hexagon?", "options": ["360°", "540°", "720°", "1080°"], "correct_answer": "720°", "difficulty": 0.5, "topic": "Geometry", "tags": ["Polygons"]},
    {"question_text": "A cube has a volume of 27 cubic units. What is the surface area?", "options": ["27", "54", "81", "108"], "correct_answer": "54", "difficulty": 0.6, "topic": "Geometry", "tags": ["3D Geometry"]},
    {"question_text": "If a rectangle has a perimeter of 20 and a width of 4, what is its area?", "options": ["16", "24", "40", "80"], "correct_answer": "24", "difficulty": 0.4, "topic": "Geometry", "tags": ["Perimeter", "Area"]},

    # Topic: Verbal / Logic
    {"question_text": "Which word is most nearly opposite to 'Ephemeral'?", "options": ["Fleeting", "Permanent", "Short-lived", "Transitory"], "correct_answer": "Permanent", "difficulty": 0.6, "topic": "Verbal", "tags": ["Antonyms"]},
    {"question_text": "Identify the synonym for 'Meticulous'.", "options": ["Careless", "Thorough", "Sloppy", "Hasty"], "correct_answer": "Thorough", "difficulty": 0.4, "topic": "Verbal", "tags": ["Synonyms"]},
    {"question_text": "Complete the analogy: 'Leaf : Tree :: Petal : ?'", "options": ["Stem", "Root", "Flower", "Seed"], "correct_answer": "Flower", "difficulty": 0.3, "topic": "Verbal", "tags": ["Analogies"]},
    {"question_text": "Select the correct usage: 'The ___ of the storm was felt across the coast.'", "options": ["Affect", "Effect", "Affected", "Effected"], "correct_answer": "Effect", "difficulty": 0.5, "topic": "Verbal", "tags": ["Vocabulary"]},
    {"question_text": "Which of these is a palindromic word?", "options": ["Level", "Listen", "Learn", "Limit"], "correct_answer": "Level", "difficulty": 0.2, "topic": "Verbal", "tags": ["Word Play"]}
]

async def seed():
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[DATABASE_NAME]
    
    # Clear existing questions
    await db.questions.delete_many({})
    
    # Insert new questions
    result = await db.questions.insert_many(questions)
    print(f"Successfully inserted {len(result.inserted_ids)} questions.")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed())
