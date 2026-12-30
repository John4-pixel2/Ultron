# AI Production Dashboard API

## 🚀 Overview
This is the backend API for the AI Production Dashboard. It provides endpoints for:

- 🤖 AI Agent Management
- 💬 Chat Interface
- 📊 System Metrics
- 📈 Analytics Data
- 🔄 Real-time Updates

## 📡 API Endpoints

### System Status
- `GET /api/system/status` - Get complete system status
- `GET /api/health` - Health check

### Agents
- `GET /api/agents` - Get all agents
- `GET /api/agents/<id>` - Get specific agent

### Chat
- `POST /api/chat` - Send message to AI agent

### Analytics
- `GET /api/analytics` - Get analytics data
- `GET /api/conversations` - Get conversation history

## 🛠️ Setup

1. This Repl is pre-configured with Flask and CORS
2. Environment variables are set in the Secrets tab
3. Click "Run" to start the API server

## 🔗 Integration with React Frontend

Your React app should call these endpoints:

```javascript
// Example API call
const response = await fetch('https://your-repl-name.repl.co/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    prompt: 'Analyze system performance',
    agent_type: 'orchestrator'
  })
});

const data = await response.json();
console.log(data.response);
```

## 🌐 Deployment

This API is designed to work with:
- React frontend on Netlify/Vercel
- Custom domains (Namecheap/Godaddy)
- Mobile responsive design

## 📊 Features

### AI Agents
- **Orchestrator**: Task coordination
- **Security Agent**: Security analysis
- **Developer Agent**: Code generation
- **Business Analyst**: Data analysis
- **Chatbot**: Customer support

### Real-time Data
- System metrics
- Agent status
- Conversation history
- Performance analytics

### Security
- CORS enabled
- Input validation
- Error handling
- Rate limiting (optional)

## 🎯 Usage

1. Start this Repl
2. Copy the Repl URL
3. Update your React app environment variables
4. Deploy your React app
5. Link your custom domain

## 📱 Mobile Support

The API is designed to work seamlessly with mobile-responsive React applications.

## 🔧 Environment Variables

Set these in the Repl Secrets tab:
- `OPENAI_API_KEY` - For real AI integration
- `SECRET_KEY` - Flask secret key

## 📈 Scaling

This free Repl can handle:
- 1000+ requests/day
- Multiple concurrent users
- Real-time updates
- Mobile traffic

For production, consider upgrading to Replit Paid or deploying to a cloud provider.
