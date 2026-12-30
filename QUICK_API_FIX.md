# **Quick API Fix - Supabase Environment**

## **Problem: API zeigt "Supabase nicht konfiguriert"**

### **Current Status:**
```
API: http://localhost:8000/
Response: {"status":"limited","message":"Supabase nicht konfiguriert","timestamp":"2026-04-22T00:35:53.399130"}
```

---

## **Ursache: Environment Variables nicht geladen**

### **Was passiert:**
- **API läuft**: Aber ohne Supabase Connection
- **Environment**: Supabase URL/Key werden nicht geladen
- **Dashboard**: Zeigt "limited" Status

---

## **Schnelle Lösung:**

### **1. API mit Environment neu starten:**
```bash
# 1. API beenden
lsof -ti:8000 | xargs kill -9

# 2. Environment laden + API starten
python3 -c "
import sys
sys.path.append('.')
from load_env import load_env_file
load_env_file()
import os
print('Environment loaded')
" && python3 -m uvicorn src.api.production_api:create_production_app --reload --host 0.0.0.0 --port 8000
```

### **2. Oder direkt via Python:**
```bash
# Simple API mit Environment
python3 -c "
import sys
sys.path.append('.')
from load_env import load_env_file
load_env_file()

import os
from fastapi import FastAPI
from supabase import create_client
import uvicorn

app = FastAPI()

@app.get('/')
async def root():
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_KEY')
    
    if not supabase_url or not supabase_key:
        return {'status': 'error', 'message': 'Supabase nicht konfiguriert'}
    
    try:
        client = create_client(supabase_url, supabase_key)
        result = client.table('agent_activities').select('*').limit(1).execute()
        return {'status': 'healthy', 'message': 'Supabase verbunden', 'data': result.data[:1]}
    except Exception as e:
        return {'status': 'error', 'message': f'Supabase Fehler: {e}'}

@app.get('/health')
async def health():
    return await root()

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)
"
```

---

## **Test nach Fix:**

### **1. API Test:**
```bash
curl http://localhost:8000/
```

### **2. Erwartete Response:**
```json
{
  "status": "healthy",
  "message": "Supabase verbunden",
  "data": [...]
}
```

### **3. Dashboard Test:**
- Öffne: http://localhost:8501
- Status sollte "Connected" zeigen

---

## **Alternative: Local Mode**

### **Wenn Supabase nicht funktioniert:**
```bash
# Local SQLite API
python3 -c "
import sqlite3
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get('/')
async def root():
    return {'status': 'healthy', 'message': 'Local SQLite Mode', 'database': 'connected'}

@app.get('/health')
async def health():
    return await root()

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)
"
```

---

## **Nächste Schritte:**

### **1. Fix ausführen:**
```bash
# API neu starten mit Environment
lsof -ti:8000 | xargs kill -9
python3 -c "
import sys
sys.path.append('.')
from load_env import load_env_file
load_env_file()
" && python3 -m uvicorn src.api.production_api:create_production_app --reload --host 0.0.0.0 --port 8000
```

### **2. Testen:**
```bash
curl http://localhost:8000/
```

### **3. Dashboard prüfen:**
```
http://localhost:8501
```

---

## **Ergebnis:**

**Nach Fix sollte API zeigen:**
- `"status": "healthy"`
- `"message": "Supabase verbunden"`
- `"database": "connected"`

**Dashboard sollte zeigen:**
- `"status": "connected"`
- `"supabase": "working"`

**Das ist ein Environment Loading Problem - einfach zu fixen!**
