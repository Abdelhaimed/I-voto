import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from models import base
from models import *  # Ensure all models are registered
from controllers import (
    organization_controller,
    system_controller,
    person_controller,
    auth_controller
)
from controllers.candidate_controller import router as candidate_router
from controllers.election_controller import router as election_router
from controllers.candidate_list_controller import router as candidate_list_router
from controllers.voter_controller import router as voter_router
from controllers.vote_token_controller import router as vote_token_router
from controllers.organization_chain_controller import router as organization_chain_router
from controllers.voter_registry_chain_controller import router as voter_registry_chain_router
from controllers.hybrid_vote_token_controller import router as hybrid_vote_token_router
from controllers.authority_token_controller import router as authority_token_router
from controllers.siwe_controller import router as siwe_router
from controllers.protected_vote_controller import router as protected_vote_router
from controllers.election_results_controller import router as election_results_router
from controllers.background_tasks_controller import router as background_tasks_router
from controllers.user_management_controller import router as user_management_router
from controllers.unified_auth_controller import router as unified_auth_router
from controllers.get_voters_for_election import router as get_voters_router
from controllers.simple_vote_controller import router as simple_vote_router
from controllers.votes_controller import router as votes_router

# Load environment variables from .env file (optional, but won't hurt)
load_dotenv()

# Database configuration
DATABASE_URL = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"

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

# Include routers
app.include_router(auth_controller.router, prefix="/api", tags=["Authentication"])  # Auth router first
app.include_router(organization_controller.router, prefix="/api/organizations", tags=["Organizations"])
app.include_router(system_controller.router, prefix="/api/system", tags=["System"])
app.include_router(person_controller.router, prefix="/api", tags=["Persons"])
app.include_router(candidate_router, prefix="/api", tags=["Candidates"])
app.include_router(election_router, prefix="/api", tags=["Elections"])
app.include_router(candidate_list_router, prefix="/api/candidate-lists", tags=["Candidate Lists"])
app.include_router(voter_router, prefix="/api", tags=["Voters"])
app.include_router(vote_token_router, prefix="/api", tags=["Vote Tokens"])
app.include_router(organization_chain_router, prefix="/api", tags=["Organizations (Chain)"])
app.include_router(voter_registry_chain_router, prefix="/api", tags=["Voter Registry (Chain)"])
app.include_router(hybrid_vote_token_router, prefix="/api", tags=["Hybrid Vote Tokens"])
app.include_router(authority_token_router, prefix="/api", tags=["Authority Tokens"])
app.include_router(siwe_router, prefix="/api", tags=["Authentication"])
app.include_router(protected_vote_router, prefix="/api", tags=["Protected Voting"])
app.include_router(election_results_router, tags=["Election Results"])
app.include_router(background_tasks_router, tags=["Background Tasks"])
app.include_router(user_management_router, prefix="/api", tags=["User Management"])
app.include_router(unified_auth_router, prefix="/api", tags=["Unified Authentication"])
app.include_router(get_voters_router, tags=["Get Voters"])
app.include_router(simple_vote_router, tags=["Simple Voting"])
app.include_router(votes_router)  # Router already has /api prefix

@app.get("/")
async def root():
    return {
        "message": "Welcome to i-voto API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.on_event("startup")
def on_startup():
    print('Attempting to create tables...')
    Base.metadata.create_all(bind=engine)
    print('Table creation attempted.') 