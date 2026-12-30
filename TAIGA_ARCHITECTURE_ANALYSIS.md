# Taiga Architecture Analysis

**Date:** 2026-12-12  
**Repository:** https://github.com/taigaio/taiga  
**Clone Location:** `/taiga-clone/`

---

## Executive Summary

Taiga is already using **FastAPI + Django** - perfect for our Taskade clone. We can use Taiga as a foundation instead of migrating from Django to FastAPI.

**Key Finding:** Taiga uses Django for ORM/admin and FastAPI for API endpoints. This is exactly what we need.

---

## 1. Technology Stack

### Backend (Python)
- **Framework:** Django 4.2.3 + FastAPI
- **Database:** PostgreSQL (via aiopg for async)
- **Task Queue:** Procrastinate (PostgreSQL-based)
- **Email:** fastapi-mailman
- **Authentication:** Custom auth system (can be replaced with Supabase Auth)

### Frontend (JavaScript/TypeScript)
- **Framework:** Angular + RxJS
- **Build Tool:** Nx (monorepo)
- **Testing:** Jest
- **Styling:** PostCSS
- **TypeScript:** Full TypeScript support

---

## 2. Backend Architecture

### Directory Structure
```
python/apps/taiga/src/taiga/
├── __main__.py          # Entry point
├── main.py              # FastAPI app
├── wsgi.py              # WSGI for Django admin
├── attachments/         # File attachments
├── auth/               # Authentication
├── base/               # Base models
├── comments/           # Comments system
├── commons/            # Common utilities
├── conf/               # Configuration
├── emails/             # Email handling
├── events/             # Event system (real-time)
├── exceptions/         # Custom exceptions
├── integrations/       # Third-party integrations
├── locale/             # i18n
├── mediafiles/         # Media file handling
├── notifications/      # Notification system
├── permissions/        # Permission system
├── projects/           # Project management
├── stories/            # User stories
├── system/             # System utilities
├── tasksqueue/         # Background tasks
├── tokens/             # Token management
├── users/              # User management
├── workflows/          # Workflow management
└── workspaces/         # Workspace management
```

### Key Modules for Taskade Clone

**Projects Module** (`projects/`)
- Project CRUD
- Project members
- Project settings

**Stories Module** (`stories/`)
- User stories (similar to tasks)
- Story relationships
- Story status

**Auth Module** (`auth/`)
- User authentication
- Token management
- **Replace with Supabase Auth**

**Events Module** (`events/`)
- Real-time events
- WebSocket support
- Perfect for real-time collaboration

**Permissions Module** (`permissions/`)
- Permission system
- **Replace with Supabase RLS**

---

## 3. Frontend Architecture

### Directory Structure
```
javascript/apps/
├── taiga/              # Main Angular app
├── taiga-e2e/          # E2E tests
├── taiga-mjml/         # Email templates
└── email-server/       # Email server
```

### Key Components

**Angular App** (`taiga/`)
- 1060 items (components, services, modules)
- RxJS for reactive programming
- Nx monorepo for build management

**Replace with:**
- React (simpler learning curve)
- shadcn/ui (pre-built components)
- Zustand (state management)
- Vite (build tool)

---

## 4. Database Schema (Django Models)

### Key Models
- **User:** Custom user model
- **Project:** Project management
- **Membership:** Project members
- **Role:** User roles
- **Story:** User stories/tasks
- **Task:** Sub-tasks
- **Comment:** Comments
- **Attachment:** File attachments

### Migration to Supabase

**Replace Django ORM with:**
- Supabase Client (Python)
- Direct SQL queries
- Supabase Auth (instead of custom auth)
- Supabase Storage (instead of local mediafiles)

**Keep:**
- Database schema structure (adapt to Supabase)
- Relationship patterns

---

## 5. Real-time Architecture

### Events Module (`events/`)
- Event system for real-time updates
- WebSocket support
- Perfect for real-time collaboration

**Integration with Taskade Clone:**
- Keep events module
- Integrate with FastAPI WebSockets
- Add Redis for scaling

---

## 6. Integration Points

### What We Can Reuse
1. **FastAPI + Django combo:** Perfect for our needs
2. **Events module:** Real-time collaboration
3. **Projects module:** Project management logic
4. **Stories module:** Task management logic
5. **Comments module:** Comment system
6. **Attachments module:** File handling

### What We Need to Replace
1. **Auth module:** Replace with Supabase Auth
2. **Permissions module:** Replace with Supabase RLS
3. **Database:** Replace Django ORM with Supabase Client
4. **Frontend:** Replace Angular with React
5. **Email:** Keep or replace with Supabase Email

### What We Need to Add
1. **AI Features:** FreeLLM integration
2. **fastsh Optimizations:** Output distillation, command batching
3. **Performance Monitoring:** Local dashboard
4. **MCP Server:** 3 tools (run, run_batch, session)
5. **Evolutionary Lab:** Agent training
6. **AI Research Laboratory:** Testing & validation

---

## 7. Implementation Strategy

### Phase 1: Foundation (Week 1-2)
- **Keep:** FastAPI + Django structure
- **Replace:** Auth with Supabase Auth
- **Replace:** Permissions with Supabase RLS
- **Replace:** Database with Supabase Client
- **Add:** FreeLLM integration

### Phase 2: Core Features (Week 3-4)
- **Keep:** Projects module (adapt to Supabase)
- **Keep:** Stories module (adapt to Supabase)
- **Keep:** Comments module (adapt to Supabase)
- **Add:** AI chat feature
- **Add:** AI suggestions

### Phase 3: Optimizations (Week 5-6)
- **Add:** Output distillation (fastsh-inspired)
- **Add:** Command batching (fastsh-inspired)
- **Add:** Performance monitoring (fastsh-inspired)
- **Add:** MCP server

### Phase 4: Frontend Migration (Week 7-8)
- **Replace:** Angular with React
- **Add:** shadcn/ui components
- **Add:** Zustand state management
- **Add:** Socket.IO client

### Phase 5: Advanced Features (Week 9-12)
- **Add:** Evolutionary Lab integration
- **Add:** AI Research Laboratory integration
- **Add:** Advanced AI features
- **Add:** Multiple views (Kanban, Calendar, Timeline)

---

## 8. Recommendations

### Use Taiga as Foundation
✅ **Pros:**
- Already uses FastAPI + Django
- Mature codebase with tested modules
- Real-time events system
- Project management logic already implemented

❌ **Cons:**
- Angular frontend (need to migrate to React)
- Django ORM (need to migrate to Supabase Client)
- Custom auth (need to migrate to Supabase Auth)

### Alternative: Start from Scratch
✅ **Pros:**
- Clean slate with our stack
- No legacy code to migrate
- Full control over architecture

❌ **Cons:**
- 3-6 months vs 1-2 months with Taiga fork
- Need to implement all features from scratch
- Higher risk of bugs

### Final Recommendation
**Use Taiga as foundation** but:
1. Keep only backend modules (FastAPI + Django)
2. Replace frontend with React (start fresh)
3. Replace auth with Supabase Auth
4. Replace database with Supabase Client
5. Add AI features and fastsh optimizations

**Estimated Time:** 3-4 months (vs 6-12 months from scratch)

---

## 9. Next Steps

### Immediate (This Week)
1. Set up Supabase project
2. Create database schema in Supabase
3. Configure Supabase Auth
4. Set up FreeLLM integration

### This Month
1. Adapt Taiga backend modules to Supabase
2. Implement basic CRUD APIs
3. Implement AI chat feature
4. Set up Evolutionary Lab

### Next Month
1. Migrate frontend to React
2. Implement fastsh optimizations
3. Set up AI Research Laboratory
4. Implement real-time collaboration

---

**Document Status:** Complete  
**Last Updated:** 2026-12-12  
**Next Review:** 2026-12-19
