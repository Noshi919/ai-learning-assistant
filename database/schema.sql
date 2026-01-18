-- AI Learning Assistant Database Schema
-- Supabase PostgreSQL Schema

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Learner Profiles Table
CREATE TABLE IF NOT EXISTS learner_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT,
    email TEXT UNIQUE,
    subjects JSONB DEFAULT '[]'::jsonb,
    goals JSONB DEFAULT '{}'::jsonb,
    learning_style TEXT,
    daily_time_available INTEGER, -- in minutes
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Study Plans Table
CREATE TABLE IF NOT EXISTS study_plans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    learner_id UUID REFERENCES learner_profiles(id) ON DELETE CASCADE,
    subject TEXT NOT NULL,
    goal TEXT NOT NULL,
    deadline DATE,
    plan_data JSONB NOT NULL, -- stores daily/weekly breakdown
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'completed', 'paused')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Progress Logs Table
CREATE TABLE IF NOT EXISTS progress_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    learner_id UUID REFERENCES learner_profiles(id) ON DELETE CASCADE,
    study_plan_id UUID REFERENCES study_plans(id) ON DELETE SET NULL,
    topic TEXT NOT NULL,
    time_spent INTEGER DEFAULT 0, -- in minutes
    completion_status TEXT CHECK (completion_status IN ('started', 'in_progress', 'completed')),
    notes TEXT,
    logged_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Assessment Results Table
CREATE TABLE IF NOT EXISTS assessment_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    learner_id UUID REFERENCES learner_profiles(id) ON DELETE CASCADE,
    study_plan_id UUID REFERENCES study_plans(id) ON DELETE SET NULL,
    topic TEXT NOT NULL,
    questions JSONB NOT NULL,
    answers JSONB NOT NULL,
    score FLOAT NOT NULL,
    accuracy FLOAT NOT NULL,
    weak_areas JSONB DEFAULT '[]'::jsonb,
    completed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Content Interactions Table
CREATE TABLE IF NOT EXISTS content_interactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    learner_id UUID REFERENCES learner_profiles(id) ON DELETE CASCADE,
    content_type TEXT NOT NULL CHECK (content_type IN ('video', 'note', 'quiz', 'recommendation')),
    content_id TEXT NOT NULL,
    interaction_type TEXT NOT NULL CHECK (interaction_type IN ('viewed', 'completed', 'skipped', 'received')),
    duration INTEGER, -- in seconds
    feedback TEXT,
    interacted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Conversation History Table
CREATE TABLE IF NOT EXISTS conversation_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    learner_id UUID REFERENCES learner_profiles(id) ON DELETE CASCADE,
    session_id UUID NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    message TEXT NOT NULL,
    intent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_study_plans_learner_id ON study_plans(learner_id);
CREATE INDEX IF NOT EXISTS idx_study_plans_status ON study_plans(status);
CREATE INDEX IF NOT EXISTS idx_progress_logs_learner_id ON progress_logs(learner_id);
CREATE INDEX IF NOT EXISTS idx_progress_logs_logged_at ON progress_logs(logged_at DESC);
CREATE INDEX IF NOT EXISTS idx_assessment_results_learner_id ON assessment_results(learner_id);
CREATE INDEX IF NOT EXISTS idx_assessment_results_completed_at ON assessment_results(completed_at DESC);
CREATE INDEX IF NOT EXISTS idx_content_interactions_learner_id ON content_interactions(learner_id);
CREATE INDEX IF NOT EXISTS idx_conversation_history_session_id ON conversation_history(session_id);
CREATE INDEX IF NOT EXISTS idx_conversation_history_created_at ON conversation_history(created_at);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Add triggers to update updated_at
CREATE TRIGGER update_learner_profiles_updated_at
    BEFORE UPDATE ON learner_profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_study_plans_updated_at
    BEFORE UPDATE ON study_plans
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Enable Row Level Security (RLS) - Optional but recommended
ALTER TABLE learner_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE study_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE progress_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE content_interactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversation_history ENABLE ROW LEVEL SECURITY;

-- Note: Add RLS policies based on your authentication strategy
-- Example policy (commented out - customize based on your auth):
-- CREATE POLICY "Users can view own data" ON learner_profiles
--     FOR SELECT USING (auth.uid() = id);
