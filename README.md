# Adaptive Diagnostic Engine

## Overview
This project implements a **1-Dimensional Adaptive Testing System** using Python FastAPI, MongoDB (Motor), and Google Gemini 2.0 AI. 

The system dynamically selects GRE-style questions based on user performance using a **Probabilistic Item Response Theory (IRT)** model with ability smoothing.

## Features
- **Adaptive Question Selection**: Questions are selected based on the nearest difficulty to current ability, with ±0.05 variation preference and ±0.2 base range expansion.
- **Ability Estimation**: Uses Probabilistic IRT logic (Logistic Function) with a smoothing factor to prevent oscillations.
- **Session-based Tracking**: Detailed tracking of ability history, difficulty ceiling, and confidence metrics.
- **Topic-wise Analytics**: Real-time accuracy metrics for topics like Arithmetic, Algebra, Geometry, and Verbal.
- **AI-Generated Study Plans**: Personalized 3-step actionable study plans generated via **Google Gemini 2.0 Flash**.
- **Production-grade Backend**: Fully asynchronous architecture with robust error handling and Pydantic v2 validation.

## Architecture
`FastAPI → Adaptive Engine → MongoDB (Motor) → Google Gemini AI`

## Adaptive Logic
The system uses the following IRT-based formula for ability updates:

1. **Expected Probability**: 
   `exp_prob = 1 / (1 + exp(-(ability - difficulty)))`
2. **IRT Update**: 
   `updated_ability = ability + 0.15 * (result - exp_prob)`
3. **Ability Smoothing**: 
   `new_ability = 0.7 * ability + 0.3 * updated_ability`

*New ability is clamped between 0.1 and 1.0.*

## API Endpoints
- `POST /test/start-test`: Initialize a session and get the first question.
- `GET /test/next-question/{session_id}`: Fetch the next adaptive question.
- `POST /test/submit-answer/{session_id}`: Submit an answer (supports A/B/C/D labels) and update state.
- `GET /test/session-summary/{session_id}`: Get diagnostic metrics and performance ceiling.
- `POST /test/generate-insights/{session_id}`: Generate a 3-step AI study plan.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   Create a `.env` file based on `.env.example`:
   ```bash
   MONGODB_URI=your_mongodb_uri
   DATABASE_NAME=adaptive_diagnostic_engine
   GEMINI_API_KEY=your_gemini_api_key
   ```

3. **Seed Data**:
   ```bash
   python scripts/seed_data.py
   ```

4. **Run Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

## AI Usage Log
AI tools used:
- **AntiG**: For architecture scaffolding and service implementation.
- **LLM Assistance**: For adaptive logic formulation and SDK migrations.
- **Gemini API**: For generating final learning insights.

### Technical Challenges Resolved:
- **Mongo ObjectId Serialization**: Standardized conversion logic across all endpoints to ensure seamless Pydantic reconstruction.
- **IRT Smoothing implementation**: Calibrated the 0.7/0.3 smoothing ratio for stable diagnostic progress.
- **Gemini SDK Migration**: Successfully migrated from `google-generativeai` to the latest `google-genai` (v2.0 Flash) SDK.
