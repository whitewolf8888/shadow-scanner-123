from backend.config import get_settings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.database import init_db
from app.api import scan_router, payments_router, auth_router

app = FastAPI(
    title="Shadow Scanner Pro",
    description="AI-Powered Passive Reconnaissance Platform - Business Edition",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS - Frontend ko allow karna
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup event
@app.on_event("startup")
async def on_startup():
    init_db()
    print("✅ Database initialized")
    print("💰 Payment system ready")
    print("🤖 AI Engine loaded")

# Include all routes
app.include_router(auth_router, prefix="/api/v1")
app.include_router(scan_router, prefix="/api/v1")
app.include_router(payments_router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": "2.0.0",
        "business_model": "freemium",
        "features": ["ai_analysis", "stripe_payments", "diff_checking"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)