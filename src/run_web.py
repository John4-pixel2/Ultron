"""
Web Server Runner

This script starts the FastAPI web server using Uvicorn.
Run this file to start the web application.
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("src.web_server:app", host="127.0.0.1", port=8000, reload=True)
