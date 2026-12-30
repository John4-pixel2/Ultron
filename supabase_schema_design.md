# Supabase Schema für Master Sommelier System

## Core Tables

### 1. users (Single Source of Truth)
```sql
CREATE TABLE users (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('developer', 'manager', 'user', 'admin')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}'
);

-- RLS: Users können nur ihre eigenen Daten sehen
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view own profile" ON users FOR SELECT USING (auth.uid() = id);
CREATE POLICY "Users can update own profile" ON users FOR UPDATE USING (auth.uid() = id);
```

### 2. agents (Swarm Orchestrator)
```sql
CREATE TABLE agents (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL, -- 'frontend', 'backend', 'security', 'devops', 'testing'
    status TEXT DEFAULT 'idle' CHECK (status IN ('idle', 'active', 'busy', 'error')),
    config JSONB DEFAULT '{}',
    capabilities TEXT[],
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_heartbeat TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- RLS: Nur authentifizierte Benutzer können Agenten sehen
ALTER TABLE agents ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Authenticated users can view agents" ON agents FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Developers and admins can manage agents" ON agents FOR ALL USING (
    auth.uid() = created_by OR 
    (SELECT role FROM users WHERE id = auth.uid()) IN ('developer', 'admin')
);
```

### 3. swarm_tasks (Task Management)
```sql
CREATE TABLE swarm_tasks (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    type TEXT NOT NULL, -- 'development', 'testing', 'security', 'deployment'
    priority TEXT DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'critical')),
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'completed', 'failed')),
    assigned_to UUID REFERENCES agents(id),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    result JSONB,
    error_message TEXT
);

-- RLS: Benutzer sehen nur ihre Tasks
ALTER TABLE swarm_tasks ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view own tasks" ON swarm_tasks FOR SELECT USING (auth.uid() = created_by);
CREATE POLICY "Users can create tasks" ON swarm_tasks FOR INSERT WITH CHECK (auth.uid() = created_by);
CREATE POLICY "Agents can update assigned tasks" ON swarm_tasks FOR UPDATE USING (assigned_to IN (
    SELECT id FROM agents WHERE status = 'active'
));
```

### 4. knowledge_base (AI University)
```sql
CREATE TABLE knowledge_base (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    category TEXT NOT NULL,
    tags TEXT[],
    source_url TEXT,
    confidence_score DECIMAL(3,2) DEFAULT 0.5,
    verified BOOLEAN DEFAULT false,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    embedding VECTOR(1536) -- Für Vektor-Suche
);

-- RLS: Alle authentifizierten Benutzer können Wissen lesen
ALTER TABLE knowledge_base ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Authenticated users can read knowledge" ON knowledge_base FOR SELECT USING (auth.role() = 'authenticated');
CREATE POLICY "Developers and admins can manage knowledge" ON knowledge_base FOR ALL USING (
    (SELECT role FROM users WHERE id = auth.uid()) IN ('developer', 'admin')
);
```

### 5. system_metrics (Monitoring)
```sql
CREATE TABLE system_metrics (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    metric_name TEXT NOT NULL,
    metric_value DECIMAL(10,4),
    tags JSONB DEFAULT '{}',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source TEXT NOT NULL -- 'agent', 'system', 'user'
);

-- RLS: Nur Admins und Developer sehen Metrics
ALTER TABLE system_metrics ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Admins and developers can view metrics" ON system_metrics FOR SELECT USING (
    (SELECT role FROM users WHERE id = auth.uid()) IN ('admin', 'developer')
);
```

### 6. conversations (Chat History)
```sql
CREATE TABLE conversations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    agent_id UUID REFERENCES agents(id),
    message TEXT NOT NULL,
    message_type TEXT NOT NULL CHECK (message_type IN ('user', 'agent', 'system')),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- RLS: Benutzer sehen nur ihre Konversationen
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view own conversations" ON conversations FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can create conversations" ON conversations FOR INSERT WITH CHECK (auth.uid() = user_id);
```

## Real-Time Subscriptions

```sql
-- Agent Heartbeat Updates
CREATE OR REPLACE FUNCTION notify_agent_heartbeat()
RETURNS TRIGGER AS $$
BEGIN
    PERFORM pg_notify('agent_heartbeat', 
        json_build_object(
            'agent_id', NEW.id,
            'status', NEW.status,
            'last_heartbeat', NEW.last_heartbeat
        )::text
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_agent_heartbeat
    AFTER UPDATE ON agents
    FOR EACH ROW
    EXECUTE FUNCTION notify_agent_heartbeat();

-- Task Status Updates
CREATE OR REPLACE FUNCTION notify_task_update()
RETURNS TRIGGER AS $$
BEGIN
    PERFORM pg_notify('task_update', 
        json_build_object(
            'task_id', NEW.id,
            'status', NEW.status,
            'assigned_to', NEW.assigned_to,
            'updated_at', NOW()
        )::text
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_task_update
    AFTER UPDATE ON swarm_tasks
    FOR EACH ROW
    EXECUTE FUNCTION notify_task_update();
```

## Stored Procedures

```sql
-- Get Agent Statistics
CREATE OR REPLACE FUNCTION get_agent_stats()
RETURNS TABLE(
    total_agents BIGINT,
    active_agents BIGINT,
    busy_agents BIGINT,
    error_agents BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*)::BIGINT,
        COUNT(*) FILTER (WHERE status = 'active')::BIGINT,
        COUNT(*) FILTER (WHERE status = 'busy')::BIGINT,
        COUNT(*) FILTER (WHERE status = 'error')::BIGINT
    FROM agents;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Get Task Summary
CREATE OR REPLACE FUNCTION get_task_summary(p_user_id UUID DEFAULT NULL)
RETURNS TABLE(
    total_tasks BIGINT,
    pending_tasks BIGINT,
    in_progress_tasks BIGINT,
    completed_tasks BIGINT,
    failed_tasks BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*)::BIGINT,
        COUNT(*) FILTER (WHERE status = 'pending')::BIGINT,
        COUNT(*) FILTER (WHERE status = 'in_progress')::BIGINT,
        COUNT(*) FILTER (WHERE status = 'completed')::BIGINT,
        COUNT(*) FILTER (WHERE status = 'failed')::BIGINT
    FROM swarm_tasks 
    WHERE p_user_id IS NULL OR created_by = p_user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Vector Search for Knowledge Base
CREATE OR REPLACE FUNCTION search_knowledge(query_vector VECTOR(1536), limit_count INT DEFAULT 5)
RETURNS TABLE(
    id UUID,
    title TEXT,
    content TEXT,
    similarity_score DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        kb.id,
        kb.title,
        kb.content,
        (kb.embedding <=> query_vector) as similarity_score
    FROM knowledge_base kb
    WHERE kb.embedding IS NOT NULL
    ORDER BY kb.embedding <=> query_vector
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;
```

## Indexes für Performance

```sql
-- Agent Queries
CREATE INDEX idx_agents_status ON agents(status);
CREATE INDEX idx_agents_type ON agents(type);
CREATE INDEX idx_agents_heartbeat ON agents(last_heartbeat);

-- Task Queries
CREATE INDEX idx_swarm_tasks_status ON swarm_tasks(status);
CREATE INDEX idx_swarm_tasks_priority ON swarm_tasks(priority);
CREATE INDEX idx_swarm_tasks_assigned_to ON swarm_tasks(assigned_to);
CREATE INDEX idx_swarm_tasks_created_by ON swarm_tasks(created_by);

-- Knowledge Base
CREATE INDEX idx_knowledge_base_category ON knowledge_base(category);
CREATE INDEX idx_knowledge_base_tags ON knowledge_base USING GIN(tags);
CREATE INDEX idx_knowledge_base_embedding ON knowledge_base USING ivfflat (embedding vector_cosine_ops);

-- Metrics
CREATE INDEX idx_system_metrics_timestamp ON system_metrics(timestamp);
CREATE INDEX idx_system_metrics_name ON system_metrics(metric_name);

-- Conversations
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_agent_id ON conversations(agent_id);
CREATE INDEX idx_conversations_created_at ON conversations(created_at);
```

## Security Policies

```sql
-- Admin Override Function
CREATE OR REPLACE FUNCTION is_admin()
RETURNS BOOLEAN AS $$
BEGIN
    RETURN (SELECT role FROM users WHERE id = auth.uid()) = 'admin';
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Developer Check Function
CREATE OR REPLACE FUNCTION is_developer()
RETURNS BOOLEAN AS $$
BEGIN
    RETURN (SELECT role FROM users WHERE id = auth.uid()) IN ('developer', 'admin');
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;
```

## Migration Strategy

1. **Phase 1**: Core Tables (users, agents, swarm_tasks)
2. **Phase 2**: Knowledge Base mit Vector Search
3. **Phase 3**: Real-Time Features und Monitoring
4. **Phase 4**: Advanced Analytics und Reporting

## Integration Points

- **Swarm Orchestrator**: `agents` + `swarm_tasks` Tabellen
- **AI University**: `knowledge_base` mit Vektor-Suche
- **Dashboard**: Real-Time Subscriptions für Live Updates
- **Security**: RLS für Multi-Tenancy
- **Monitoring**: `system_metrics` für Health Checks
