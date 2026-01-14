from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager

# Import routers
from routes import auth, tenants, users, requisitions, candidates, app_submissions, ai

load_dotenv()

# MongoDB connection
mongo_client = None
db = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global mongo_client, db
    mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    mongo_client = AsyncIOMotorClient(mongo_url)
    db = mongo_client.staffing_platform
    
    # Create indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("tenant_id")
    await db.tenants.create_index("domain", unique=True)
    await db.tenants.create_index("subdomain", unique=True)
    await db.requisitions.create_index("tenant_id")
    await db.requisitions.create_index("status")
    await db.requisitions.create_index("created_by")
    await db.candidates.create_index("tenant_id")
    await db.candidates.create_index("email")
    await db.candidates.create_index([("tenant_id", 1), ("email", 1)], unique=True)
    await db.applications.create_index("tenant_id")
    await db.applications.create_index("requisition_id")
    await db.applications.create_index("candidate_id")
    await db.applications.create_index("status")
    await db.applications.create_index([("requisition_id", 1), ("candidate_id", 1), ("tenant_id", 1)], unique=True)
    await db.vendor_requisitions.create_index("vendor_id")
    await db.vendor_requisitions.create_index("requisition_id")
    await db.vendor_requisitions.create_index("client_tenant_id")
    await db.audit_logs.create_index("tenant_id")
    await db.audit_logs.create_index("user_id")
    
    print("✅ Connected to MongoDB")
    yield
    
    # Shutdown
    mongo_client.close()
    print("❌ Disconnected from MongoDB")

app = FastAPI(
    title="AI Staffing Platform API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware to attach database to request
@app.middleware("http")
async def add_db_to_request(request: Request, call_next):
    request.state.db = db
    response = await call_next(request)
    return response

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(tenants.router, prefix="/api/tenants", tags=["Tenants"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(requisitions.router, prefix="/api/requisitions", tags=["Requisitions"])
app.include_router(candidates.router, prefix="/api/candidates", tags=["Candidates"])
app.include_router(app_submissions.router, prefix="/api/applications", tags=["Applications"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI Features"])

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AI Staffing Platform",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
