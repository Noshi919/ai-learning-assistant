# AI-Powered Personalized Study Assistant

A 24/7 personal tutor and mentor built with React, FastAPI, LangGraph, and Supabase.

## Features

- **Adaptive Study Plans**: Generates time-bound, realistic study schedules based on your goals.
- **AI Tutor**: Instant doubt-solving with step-by-step explanations and analogies.
- **Progress Tracking**: Visual analytics, performance history, and mastery insights.
- **Smart Recommendations**: Tailored content suggestions (videos, notes) based on your performance.
- **Interactive Quizzes**: Adaptive assessments that adjust difficulty based on your accuracy.
- **Motivational Support**: Empathetic nududges and reminders to keep you on track.

## Tech Stack

- **Frontend**: React (Vite), Recharts, React Markdown, CSS3
- **Backend**: Python, FastAPI, LangGraph, LangChain, OpenAI GPT-4
- **Database**: Supabase (PostgreSQL)

## Getting Started

### Prerequisites

- Node.js & npm
- Python 3.9+
- OpenAI API Key
- Supabase Project

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file based on `.env.example`:
   ```bash
   cp .env.example .env
   ```
5. Fill in your `OPENAI_API_KEY`, `SUPABASE_URL`, and `SUPABASE_KEY`.
6. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
4. Access the app at `http://localhost:5173`.

### Database Setup

1. Run the SQL script found in `database/schema.sql` in your Supabase SQL Editor.

## Architecture

The system uses **LangGraph** to manage the adaptive learning flow:
- `start_node`: Session initialization
- `intent_router`: Intent classification using GPT-4
- `study_plan_node`: Conversational plan creation
- `doubt_solver_node`: Step-by-step tutoring
- `assessment_node`: Adaptive quiz generation
- `progress_tracker_node`: Learning analytics logic
- `content_recommendation_node`: Resource suggestion
- `motivation_node`: Empathetic support
