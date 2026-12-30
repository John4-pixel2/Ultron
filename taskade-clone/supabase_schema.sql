-- Taskade Clone - Supabase Database Schema
-- Based on TASKADE_CLONE_SPEC.md

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Teams
CREATE TABLE teams (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    description TEXT,
    owner_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Team Members
CREATE TABLE team_members (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID REFERENCES teams(id) ON DELETE CASCADE,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('owner', 'admin', 'member', 'viewer')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(team_id, user_id)
);

-- Projects
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    description TEXT,
    team_id UUID REFERENCES teams(id) ON DELETE CASCADE,
    created_by UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Tasks
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'backlog' CHECK (status IN ('backlog', 'todo', 'in_progress', 'done', 'cancelled')),
    priority TEXT NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    assignee_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    due_date TIMESTAMP WITH TIME ZONE,
    parent_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    created_by UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- AI Interactions
CREATE TABLE ai_interactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    prompt TEXT NOT NULL,
    response TEXT,
    tokens_used INTEGER DEFAULT 0,
    cost DECIMAL(10, 4) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Performance Metrics
CREATE TABLE performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    command TEXT NOT NULL,
    duration_ms FLOAT NOT NULL,
    tokens_saved INTEGER DEFAULT 0,
    cost_saved DECIMAL(10, 4) DEFAULT 0,
    context_trimmed_kb FLOAT DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_team_members_team_id ON team_members(team_id);
CREATE INDEX idx_team_members_user_id ON team_members(user_id);
CREATE INDEX idx_projects_team_id ON projects(team_id);
CREATE INDEX idx_projects_created_by ON projects(created_by);
CREATE INDEX idx_tasks_project_id ON tasks(project_id);
CREATE INDEX idx_tasks_assignee_id ON tasks(assignee_id);
CREATE INDEX idx_tasks_parent_id ON tasks(parent_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_ai_interactions_task_id ON ai_interactions(task_id);
CREATE INDEX idx_ai_interactions_project_id ON ai_interactions(project_id);
CREATE INDEX idx_ai_interactions_user_id ON ai_interactions(user_id);
CREATE INDEX idx_performance_metrics_created_at ON performance_metrics(created_at);

-- Row Level Security (RLS)

-- Teams
ALTER TABLE teams ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own teams" 
ON teams FOR SELECT 
USING (auth.uid() = owner_id);

CREATE POLICY "Users can create teams" 
ON teams FOR INSERT 
WITH CHECK (auth.uid() = owner_id);

CREATE POLICY "Owners can update teams" 
ON teams FOR UPDATE 
USING (auth.uid() = owner_id);

CREATE POLICY "Owners can delete teams" 
ON teams FOR DELETE 
USING (auth.uid() = owner_id);

-- Team Members
ALTER TABLE team_members ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Team members can view team membership" 
ON team_members FOR SELECT 
USING (
    auth.uid() = user_id OR
    EXISTS (SELECT 1 FROM teams WHERE id = team_id AND owner_id = auth.uid())
);

CREATE POLICY "Owners can add members" 
ON team_members FOR INSERT 
WITH CHECK (
    EXISTS (SELECT 1 FROM teams WHERE id = team_id AND owner_id = auth.uid())
);

CREATE POLICY "Owners can remove members" 
ON team_members FOR DELETE 
USING (
    EXISTS (SELECT 1 FROM teams WHERE id = team_id AND owner_id = auth.uid())
);

-- Projects
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Team members can view projects" 
ON projects FOR SELECT 
USING (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = projects.team_id AND user_id = auth.uid()
    )
);

CREATE POLICY "Team admins can create projects" 
ON projects FOR INSERT 
WITH CHECK (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = projects.team_id 
        AND user_id = auth.uid() 
        AND role IN ('owner', 'admin')
    )
);

CREATE POLICY "Team admins can update projects" 
ON projects FOR UPDATE 
USING (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = projects.team_id 
        AND user_id = auth.uid() 
        AND role IN ('owner', 'admin')
    )
);

CREATE POLICY "Team admins can delete projects" 
ON projects FOR DELETE 
USING (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = projects.team_id 
        AND user_id = auth.uid() 
        AND role IN ('owner', 'admin')
    )
);

-- Tasks
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Team members can view tasks" 
ON tasks FOR SELECT 
USING (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = (SELECT team_id FROM projects WHERE id = tasks.project_id) 
        AND user_id = auth.uid()
    )
);

CREATE POLICY "Team members can create tasks" 
ON tasks FOR INSERT 
WITH CHECK (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = (SELECT team_id FROM projects WHERE id = tasks.project_id) 
        AND user_id = auth.uid() 
        AND role IN ('owner', 'admin', 'member')
    )
);

CREATE POLICY "Team members can update tasks" 
ON tasks FOR UPDATE 
USING (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = (SELECT team_id FROM projects WHERE id = tasks.project_id) 
        AND user_id = auth.uid() 
        AND role IN ('owner', 'admin', 'member')
    )
);

CREATE POLICY "Team admins can delete tasks" 
ON tasks FOR DELETE 
USING (
    EXISTS (
        SELECT 1 FROM team_members 
        WHERE team_id = (SELECT team_id FROM projects WHERE id = tasks.project_id) 
        AND user_id = auth.uid() 
        AND role IN ('owner', 'admin')
    )
);

-- AI Interactions
ALTER TABLE ai_interactions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own AI interactions" 
ON ai_interactions FOR SELECT 
USING (auth.uid() = user_id);

CREATE POLICY "Users can create AI interactions" 
ON ai_interactions FOR INSERT 
WITH CHECK (auth.uid() = user_id);

-- Performance Metrics (local only, no RLS needed)
-- This table is for local monitoring only, no sensitive data

-- Functions for updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers for updated_at
CREATE TRIGGER update_teams_updated_at BEFORE UPDATE ON teams
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_projects_updated_at BEFORE UPDATE ON projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
