import uvicorn
from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health_check():
    return {"status": "success", "message": "API is running"}


if __name__ == "__main__":
    print("Starting server...")
    print("Access the API at: http://localhost:8000/health")
    print("Press Ctrl+C to stop")
    uvicorn.run(app, host="0.0.0.0", port=8000)
