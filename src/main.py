from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine
from .models import base, user, election, system

# Create database tables
base.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="i-voto API",
    description="Secure voting system with zero-knowledge proofs",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Welcome to i-voto API",
        "version": "1.0.0",
        "status": "operational"
    }

# Import and include routers here
# from .routers import users, elections, auth, etc.
# app.include_router(users.router)
# app.include_router(elections.router)
# app.include_router(auth.router) 