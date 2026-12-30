# Integration System

Comprehensive integration framework for all AI System dashboards with cross-dashboard communication, unified AI chatbot, and shared features.

## Components

### 1. Cross-Dashboard Integration (`dashboard_integration.py`)
Central hub for connecting all dashboards with shared state and communication.

**Features:**
- **Message System**: Real-time communication between dashboards
- **Shared State**: Common data and status across all dashboards
- **Navigation**: Seamless switching between dashboards
- **Activity Feed**: Cross-dashboard activity tracking
- **Collaboration**: Shared notes and quick updates

**Usage:**
```python
from src.integration.dashboard_integration import initialize_dashboard, render_integration_widgets, DashboardType

# Initialize dashboard
initialize_dashboard(DashboardType.AI_PRODUCTION, "ai_production_dashboard")

# Render integration widgets
render_integration_widgets()
```

**Dashboard Types:**
- `AI_PRODUCTION` - AI Production Dashboard (Port 8501)
- `FEEDBACK` - Feedback Dashboard (Port 8502)
- `MODERN_SOMMELIER` - Modern Master Sommelier (Port 8503)
- `PARAKEET` - Parakeet Style UI (Port 8504)
- `MASTERSCHOOL` - Masterschool Learning Dashboard (Port 8510)
- `MONITORING` - Monitoring Dashboard (Port 8508)

**Message Types:**
- `USER_ACTION` - User interactions
- `SYSTEM_ALERT` - System notifications
- `DATA_UPDATE` - Data synchronization
- `NAVIGATION` - Dashboard navigation
- `COLLABORATION` - Collaborative features
- `STATUS_UPDATE` - Status changes

### 2. Unified AI Chatbot (`ai_chatbot_unified.py`)
Intelligent AI assistant integrated across all dashboards with context awareness.

**Features:**
- **Multi-Mode**: General, Technical, Analysis, Collaboration, Help
- **Context Awareness**: Dashboard-specific knowledge and shared context
- **Conversation History**: Persistent chat sessions
- **Capability System**: Specialized skills for different tasks
- **Cross-Dashboard**: Unified experience across all dashboards

**Chatbot Modes:**
- **General**: Navigation, system overview, basic assistance
- **Technical**: Debugging, troubleshooting, performance issues
- **Analysis**: System analysis, metrics, insights
- **Collaboration**: Cross-dashboard coordination, sharing
- **Help**: Documentation, tutorials, guidance

**Usage:**
```python
from src.integration.ai_chatbot_unified import render_chatbot

# Render chatbot interface
render_chatbot("Dashboard Name")
```

**Capabilities:**
- Dashboard Navigation Help
- System Analysis & Insights
- Technical Support & Debugging
- Collaboration Features
- Help & Documentation

## Integration Guide

### Step 1: Add to Dashboard
```python
# Add imports
from src.integration.dashboard_integration import initialize_dashboard, render_integration_widgets, DashboardType
from src.integration.ai_chatbot_unified import render_chatbot

# Initialize dashboard
initialize_dashboard(DashboardType.AI_PRODUCTION, "dashboard_id")

# Render widgets (usually in sidebar)
render_integration_widgets()

# Render chatbot (usually in main content)
render_chatbot("Dashboard Name")
```

### Step 2: Handle Integration
```python
try:
    # Integration code here
    initialize_dashboard(DashboardType.AI_PRODUCTION, "ai_production_dashboard")
    render_integration_widgets()
    render_chatbot("AI Production Dashboard")
except ImportError as e:
    st.sidebar.info(f"Integration features unavailable: {e}")
```

### Step 3: Custom Handlers
```python
from src.integration.dashboard_integration import get_integration

integration = get_integration()

# Register custom message handler
def custom_handler(message):
    if message.type == MessageType.USER_ACTION:
        # Handle user action
        pass

integration.register_handler(MessageType.USER_ACTION, custom_handler)
```

## Data Storage

### Dashboard State
- **Location**: `.mission_data/dashboard_state.json`
- **Content**: Active dashboards, user counts, shared data
- **Format**: JSON with real-time updates

### Cross-Dashboard Messages
- **Location**: `.mission_data/cross_dashboard_messages.json`
- **Content**: Message history between dashboards
- **Retention**: Last 1000 messages
- **Format**: JSON with timestamps and metadata

### Chatbot Conversations
- **Location**: `.mission_data/chatbot_conversations.json`
- **Content**: Chat history across all dashboards
- **Format**: JSON with session management

### Chatbot Context
- **Location**: `.mission_data/chatbot_context.json`
- **Content**: Shared context and learning data
- **Format**: JSON with persistent knowledge

## Features in Detail

### Navigation Widget
- **Dashboard Overview**: Current dashboard and active count
- **Quick Switching**: One-click navigation between dashboards
- **Port Mapping**: Automatic URL generation
- **Status Indicators**: Visual feedback for dashboard states

### Shared Status Widget
- **System Overview**: Active dashboards and total users
- **Individual Status**: Per-dashboard health indicators
- **Real-time Updates**: Live status changes
- **Performance Metrics**: Quick performance overview

### Activity Feed
- **Recent Activity**: Last 10 cross-dashboard actions
- **Message Types**: Navigation, user actions, system alerts
- **Timestamps**: Precise activity timing
- **Auto-refresh**: Real-time feed updates

### Collaboration Widget
- **Shared Notes**: Collaborative note-taking across dashboards
- **Quick Updates**: Status broadcasting to all users
- **Author Tracking**: Clear attribution of contributions
- **Timestamping**: Activity chronology

### AI Chatbot Interface
- **Mode Selection**: Specialized interaction modes
- **Context Display**: Current dashboard awareness
- **Conversation History**: Persistent chat sessions
- **Quick Actions**: Pre-defined common queries
- **Capability Display**: Available skills description

## Advanced Usage

### Custom Message Types
```python
# Define custom message type
class CustomMessageType(Enum):
    CUSTOM_ALERT = "custom_alert"

# Send custom message
integration.send_message(
    CustomMessageType.CUSTOM_ALERT,
    {"message": "Custom alert", "data": {...}},
    target=DashboardType.MONITORING
)
```

### Shared Data Patterns
```python
# Update shared data
integration.update_shared_data("system_metrics", {
    "cpu_usage": 75.2,
    "memory_usage": 82.1,
    "response_time": 1.45
})

# Get shared data
metrics = integration.get_shared_data("system_metrics")
```

### Chatbot Customization
```python
# Add custom capability
custom_capability = ChatbotCapability(
    name="Custom Analysis",
    description="Perform custom data analysis",
    mode=ChatbotMode.ANALYSIS,
    requires_context=True,
    examples=["Analyze custom data", "Custom insights"]
)

chatbot.capabilities.append(custom_capability)
```

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure integration modules are in `src/integration/`
   - Check Python path includes project root
   - Verify virtual environment activation

2. **Message Not Received**
   - Check dashboard registration
   - Verify message target specification
   - Review message handler registration

3. **Chatbot Not Responding**
   - Confirm dashboard context is set
   - Check chatbot initialization
   - Verify async/await usage

4. **State Not Persisting**
   - Check file permissions in `.mission_data/`
   - Verify JSON serialization
   - Review error logs

### Debug Mode
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Check integration status
integration = get_integration()
print(f"Current dashboard: {integration.current_dashboard}")
print(f"Active dashboards: {integration.get_active_dashboards()}")
```

## Performance Considerations

### Optimization Tips
- **Message Filtering**: Only subscribe to needed message types
- **State Caching**: Cache frequently accessed shared data
- **Conversation Limits**: Limit conversation history display
- **Async Operations**: Use async for chatbot responses

### Resource Usage
- **Memory**: ~10MB for full integration system
- **Storage**: ~1MB for 1000 messages + state
- **Network**: Minimal - only cross-dashboard communication
- **CPU**: Low - event-driven architecture

## Security

### Data Protection
- **Local Storage**: All data stored locally
- **No External APIs**: No external service dependencies
- **Session Isolation**: Separate chat sessions per user
- **Input Validation**: All user inputs sanitized

### Access Control
- **Dashboard Registration**: Only registered dashboards can communicate
- **Message Validation**: Message structure validation
- **Error Handling**: Graceful degradation on errors
- **Logging**: Comprehensive audit trail

## Future Enhancements

### Planned Features
- **Real-time WebSockets**: Live communication without polling
- **User Authentication**: Cross-dashboard user management
- **Advanced Analytics**: Usage patterns and insights
- **Mobile Support**: Responsive design optimization
- **Plugin System**: Extensible capability framework

### Integration Roadmap
1. **Phase 1**: Core integration (✅ Complete)
2. **Phase 2**: Advanced chatbot features
3. **Phase 3**: Real-time communication
4. **Phase 4**: Analytics and insights
5. **Phase 5**: Mobile and performance optimization

## Support

### Documentation
- **Integration Guide**: This document
- **API Reference**: Inline code documentation
- **Examples**: Sample implementations
- **Troubleshooting**: Common issues and solutions

### Getting Help
- **Check Logs**: `.mission_data/` directory for error logs
- **Review Examples**: Sample dashboard implementations
- **Test Integration**: Use development mode for testing
- **Community**: Project issues and discussions
