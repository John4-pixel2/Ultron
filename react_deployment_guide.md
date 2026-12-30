# AI Production Dashboard - Deployment Guide

## 🚀 Complete Deployment Strategy

### Architecture Overview
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React App     │    │   Replit API    │    │   Custom Domain  │
│  (Namecheap/    │◄──►│   (AI Backend)  │◄──►│   (Namecheap/    │
│   Godaddy)      │    │                 │    │   Godaddy)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Step 1: React App Setup

### 1.1 Create React App
```bash
npx create-react-app ai-dashboard --template typescript
cd ai-dashboard
```

### 1.2 Install Dependencies
```bash
npm install react-router-dom axios recharts
npm install @types/react @types/react-dom
```

### 1.3 File Structure
```
ai-dashboard/
├── src/
│   ├── components/
│   │   ├── AgentDashboard.tsx
│   │   ├── OrchestratorChat.tsx
│   │   ├── Navigation.tsx
│   │   └── HallOfAgents.tsx
│   ├── App.tsx
│   ├── index.tsx
│   └── App.css
├── public/
│   └── index.html
└── package.json
```

## 🔧 Step 2: Replit API Setup

### 2.1 Create Replit Account
1. Go to [replit.com](https://replit.com)
2. Sign up for free account
3. Create new Repl: "Python Web Server"

### 2.2 API Server Code
```python
# main.py (Replit)
from flask import Flask, jsonify, request
from flask_cors import CORS
import openai
import os

app = Flask(__name__)
CORS(app)

# Configure OpenAI (or your preferred AI)
openai.api_key = os.environ.get('OPENAI_API_KEY')

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    prompt = data.get('prompt', '')
    agent_type = data.get('agent_type', 'orchestrator')

    # AI processing logic here
    response = f"AI response from {agent_type}: {prompt}"

    return jsonify({'response': response})

@app.route('/api/system/status', methods=['GET'])
def system_status():
    return jsonify({
        'agents': [
            {'id': 'orchestrator', 'name': 'AI Orchestrator', 'status': 'active'},
            {'id': 'security', 'name': 'Security Agent', 'status': 'active'}
        ],
        'metrics': {
            'total_tasks': 988,
            'avg_response_time': 1.22,
            'overall_success_rate': 0.95
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

### 2.3 Replit Environment Variables
```bash
# In Replit Secrets tab
OPENAI_API_KEY=your_openai_key_here
REPLIT_DOMAIN=your-app-name.repl.co
```

## 🌐 Step 3: Domain Setup (Namecheap)

### 3.1 Buy Domain
1. Go to [Namecheap](https://namecheap.com)
2. Search for available domain
3. Purchase domain (usually $10-15/year)

### 3.2 DNS Configuration
```
Type: A Record
Name: @
Value: Your Replit IP (find in Replit settings)
TTL: 1 Hour

Type: CNAME
Name: www
Value: your-domain.com
TTL: 1 Hour
```

### 3.3 Alternative: Godaddy
1. Buy domain on [Godaddy](https://godaddy.com)
2. Go to DNS Management
3. Add A Record pointing to Replit IP
4. Add CNAME for www subdomain

## 🚀 Step 4: Deployment

### 4.1 Build React App
```bash
npm run build
```

### 4.2 Deploy to Static Hosting
Options:
- **Netlify** (Free): Drag and drop build folder
- **Vercel** (Free): Connect GitHub repo
- **GitHub Pages** (Free): Use gh-pages branch
- **Firebase Hosting** (Free tier): Firebase CLI deploy

### 4.3 Environment Configuration
Create `.env` file:
```bash
REACT_APP_AI_API_URL=https://your-repl-app.repl.co/api
REACT_APP_REPLIT_API_URL=https://your-repl-app.repl.co/api
```

## 🔗 Step 5: Integration

### 5.1 Update React App
In `App.tsx`, update API URLs:
```typescript
const AI_API_URL = process.env.REACT_APP_AI_API_URL || 'http://localhost:8000/api';
const REPLIT_API_URL = process.env.REACT_APP_REPLIT_API_URL || 'https://your-repl-app.repl.co/api';
```

### 5.2 Test Integration
```bash
# Start React app
npm start

# Test API calls to Replit
curl https://your-repl-app.repl.co/api/system/status
```

## 📱 Step 6: Mobile Optimization

### 6.1 Responsive Design
- CSS Grid and Flexbox
- Mobile-first approach
- Touch-friendly interfaces

### 6.2 PWA Features
```bash
npm install @craco/craco workbox-webpack-plugin
```

## 🛡️ Step 7: Security

### 7.1 HTTPS
- Enable SSL certificate (free with Let's Encrypt)
- Force HTTPS redirects
- Secure API endpoints

### 7.2 API Security
```python
# In Replit
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(app, key_func=get_remote_address)

@app.route('/api/chat', methods=['POST'])
@limiter.limit("10 per minute")
def chat():
    # Your chat logic
```

## 📊 Step 8: Monitoring

### 8.1 Analytics
```javascript
// Add Google Analytics
import ReactGA from 'react-ga';

ReactGA.initialize('GA_TRACKING_ID');
ReactGA.pageview(window.location.pathname);
```

### 8.2 Error Tracking
```bash
npm install @sentry/react
```

## 🔄 Step 9: CI/CD

### 9.1 GitHub Actions
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production
on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Node.js
        uses: actions/setup-node@v2
        with:
          node-version: '18'
      - name: Install dependencies
        run: npm install
      - name: Build
        run: npm run build
      - name: Deploy
        run: # Your deployment command
```

## 💰 Cost Analysis

### Monthly Costs:
- **Domain**: $10-15/year (Namecheap/Godaddy)
- **Replit**: Free (Hobby tier)
- **Hosting**: Free (Netlify/Vercel)
- **API Calls**: $5-20 (depending on usage)

### Total: ~$15-35/month

## 🎯 Quick Start Commands

```bash
# 1. Create React app
npx create-react-app ai-dashboard --template typescript
cd ai-dashboard

# 2. Install dependencies
npm install react-router-dom axios recharts

# 3. Copy provided files to src/
# 4. Update .env with your Replit URL
# 5. Build and deploy
npm run build

# 6. Deploy to Netlify (drag and drop build folder)
# 7. Update domain DNS to point to Netlify
```

## 🌐 Final URLs

- **React App**: https://your-domain.com
- **Replit API**: https://your-app.repl.co
- **Direct AI**: https://your-domain.com/orchestrator

## 🎉 Success Indicators

✅ React app loads on custom domain
✅ API calls to Replit work
✅ AI responses are functional
✅ Mobile responsive design
✅ HTTPS enabled
✅ Fast loading (<3 seconds)

## 🆘 Troubleshooting

### Common Issues:
1. **CORS errors**: Add CORS headers in Replit
2. **API not reachable**: Check Replit is running
3. **Domain not pointing**: Wait 24-48 hours for DNS
4. **Build fails**: Check TypeScript errors

### Support:
- Replit Docs: https://docs.replit.com
- React Docs: https://reactjs.org/docs
- Namecheap Support: 24/7 chat
- Godaddy Support: 24/7 phone
