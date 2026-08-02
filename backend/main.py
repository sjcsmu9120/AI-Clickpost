import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.api import router as api_router
from app.config import settings

app = FastAPI(
    title="ClickPost AI Intent Capture & Outbound Activation Engine",
    description="Python FastAPI backend providing multi-source signal ingestion, explainable intent scoring, and personalized outbound sequence generation for ClickPost's ICP.",
    version="1.0.0"
)

# Configure CORS for Frontend React app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(api_router)

@app.get("/")
def root():
    return {
        "message": "ClickPost AI Intent Engine API is running.",
        "documentation": "/docs",
        "health": "/api/v1/health"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=True)
