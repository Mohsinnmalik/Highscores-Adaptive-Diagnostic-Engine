from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db.mongodb import connect_to_mongo, close_mongo_connection
from .api.endpoints import test

app = FastAPI(
    title="Adaptive Diagnostic Engine",
    description="Probabilistic Adaptive Testing API with IRT and AI Insights",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()

# Register Routers
app.include_router(test.router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to Adaptive Diagnostic Engine API",
        "docs": "/docs",
        "status": "active"
    }
