print("auth_controller loaded")
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
from schemas.auth import LoginRequest, RegisterRequest, AuthResponse
from services.auth_service import AuthService
from utils.auth import decode_token
from models.user import User, UserType

router = APIRouter(
    prefix="/auth",
    tags=["authentication"]
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user."""
    token_data = decode_token(token)
    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

@router.post("/register", 
    response_model=AuthResponse,
    description="Register a new user in the system",
    responses={
        201: {
            "description": "Successfully registered user",
            "content": {
                "application/json": {
                    "examples": {
                        "super_admin": {
                            "summary": "Super Admin Registration",
                            "value": {
                                "email": "admin@example.com",
                                "password": "secretpassword",
                                "user_type": "super_admin"
                            }
                        },
                        "org_admin": {
                            "summary": "Organization Admin Registration",
                            "value": {
                                "email": "orgadmin@example.com",
                                "password": "secretpassword",
                                "user_type": "org_admin",
                                "first_name": "John",
                                "last_name": "Doe",
                                "document_id": "123456789",
                                "organization_id": 1,
                                "phone_number": "+1234567890",
                                "address": "123 Main St"
                            }
                        },
                        "voter": {
                            "summary": "Voter Registration",
                            "value": {
                                "email": "voter@example.com",
                                "password": "secretpassword",
                                "user_type": "voter",
                                "first_name": "Jane",
                                "last_name": "Smith",
                                "document_id": "987654321",
                                "organization_id": 1
                            }
                        }
                    }
                }
            }
        },
        400: {"description": "Email already registered or invalid data"}
    }
)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user in the system.
    
    You can register different types of users:
    - **super_admin**: System administrator (no person data required)
    - **org_admin**: Organization administrator (requires person data and organization_id)
    - **voter**: Regular voter (requires person data and organization_id)
    - **candidate**: Election candidate (requires person data and organization_id)
    
    Person-related fields (first_name, last_name, etc.) are optional for super_admin but required for other roles.
    """
    service = AuthService(db)
    return service.register(request)

@router.post("/login", 
    response_model=AuthResponse,
    description="Login to get access token",
    responses={
        200: {
            "description": "Successfully logged in",
            "content": {
                "application/json": {
                    "example": {
                        "email": "user@example.com",
                        "password": "secretpassword"
                    }
                }
            }
        },
        401: {"description": "Incorrect email or password"}
    }
)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Login with email and password to get an access token.
    
    The response includes:
    - **access_token**: JWT token to use for authenticated requests
    - **token_type**: Type of token (bearer)
    - **user_id**: ID of the logged-in user
    - **email**: Email of the logged-in user
    - **user_type**: Type of user (super_admin, org_admin, voter, candidate)
    """
    service = AuthService(db)
    return service.login(request)

@router.post("/token", 
    response_model=AuthResponse,
    description="OAuth2 compatible token login",
    include_in_schema=True  # Show in docs even though it's mainly for OAuth2
)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible token endpoint.
    
    This endpoint is compatible with OAuth2 password flow:
    - **username**: Use your email
    - **password**: Your password
    
    Returns the same response as the /login endpoint.
    """
    request = LoginRequest(email=form_data.username, password=form_data.password)
    service = AuthService(db)
    return service.login(request) 