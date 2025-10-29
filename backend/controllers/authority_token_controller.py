from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from services.authority_token_service import AuthorityTokenService
from schemas.authority_token import (
    AuthorityTokenCreateRequest,
    AuthorityTokenResponse,
    AuthorityTokenUseRequest,
    AuthorityTokenVerifyRequest,
    AuthorityTokenStatusResponse
)
from typing import Dict, Any


router = APIRouter(prefix="/authority-tokens", tags=["Authority Tokens"])


@router.post(
    "/create",
    response_model=AuthorityTokenResponse,
    description="Create and sign an authority token for a voter.",
    responses={
        200: {
            "description": "Authority token created and signed",
            "content": {
                "application/json": {
                    "example": {
                        "token": "abc123...",
                        "token_hash": "def456...",
                        "signature": {
                            "v": 27,
                            "r": "0x1234...",
                            "s": "0x5678..."
                        },
                        "voter_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6",
                        "election_id": 1,
                        "tx_hash": "0x9abc..."
                    }
                }
            }
        },
        400: {"description": "Invalid input or configuration error"}
    }
)
def create_authority_token(
    payload: AuthorityTokenCreateRequest,
    db: Session = Depends(get_db)
):
    try:
        service = AuthorityTokenService()
        result = service.create_and_sign_token(
            voter_address=payload.voter_address,
            election_id=payload.election_id,
            org_id=payload.org_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/use",
    response_model=Dict[str, str],
    description="Use an authority token to vote.",
    responses={
        200: {
            "description": "Token used successfully",
            "content": {
                "application/json": {
                    "example": {
                        "tx_hash": "0xdef456...",
                        "status": "success"
                    }
                }
            }
        },
        400: {"description": "Invalid token or signature"}
    }
)
def use_authority_token(
    payload: AuthorityTokenUseRequest,
    db: Session = Depends(get_db)
):
    try:
        service = AuthorityTokenService()
        
        # Verify signature first
        is_valid = service.verify_token_signature(
            token_hash=payload.token_hash,
            voter_address=payload.voter_address,
            v=payload.signature["v"],
            r=payload.signature["r"],
            s=payload.signature["s"]
        )
        
        if not is_valid:
            raise HTTPException(status_code=400, detail="Invalid signature")
        
        # Use token
        tx_hash = service.use_token_onchain(
            token_hash=payload.token_hash,
            v=payload.signature["v"],
            r=payload.signature["r"],
            s=payload.signature["s"]
        )
        
        return {"tx_hash": tx_hash, "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/verify",
    response_model=Dict[str, Any],
    description="Verify an authority token signature.",
    responses={
        200: {
            "description": "Token verification result",
            "content": {
                "application/json": {
                    "example": {
                        "valid_signature": True,
                        "used": False,
                        "status": "valid"
                    }
                }
            }
        }
    }
)
def verify_authority_token(
    payload: AuthorityTokenVerifyRequest,
    db: Session = Depends(get_db)
):
    try:
        service = AuthorityTokenService()
        
        # Verify signature
        valid_signature = service.verify_token_signature(
            token_hash=payload.token_hash,
            voter_address=payload.voter_address,
            v=payload.signature["v"],
            r=payload.signature["r"],
            s=payload.signature["s"]
        )
        
        # Check if used
        used = service.is_token_used(payload.token_hash)
        
        return {
            "valid_signature": valid_signature,
            "used": used,
            "status": "valid" if valid_signature and not used else "invalid"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/status/{token_hash}",
    response_model=Dict[str, Any],
    description="Get the status of an authority token.",
    responses={
        200: {
            "description": "Token status information",
            "content": {
                "application/json": {
                    "example": {
                        "token_hash": "def456...",
                        "used": False,
                        "valid": True
                    }
                }
            }
        }
    }
)
def get_token_status(
    token_hash: str,
    db: Session = Depends(get_db)
):
    try:
        service = AuthorityTokenService()
        used = service.is_token_used(token_hash)
        
        return {
            "token_hash": token_hash,
            "used": used,
            "valid": True
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/batch-create",
    response_model=Dict[str, Any],
    description="Create multiple authority tokens for voters in an election.",
    responses={
        200: {
            "description": "Batch token creation result",
            "content": {
                "application/json": {
                    "example": {
                        "tokens_created": 5,
                        "election_id": 1,
                        "tx_hashes": ["0xabc...", "0xdef..."],
                        "tokens": [
                            {
                                "token": "abc123...",
                                "token_hash": "def456...",
                                "voter_address": "0x742d35Cc...",
                                "signature": {"v": 27, "r": "0x1234...", "s": "0x5678..."}
                            }
                        ]
                    }
                }
            }
        }
    }
)
def batch_create_tokens(
    voter_addresses: list,
    election_id: int,
    org_id: int,
    db: Session = Depends(get_db)
):
    try:
        service = AuthorityTokenService()
        results = []
        tx_hashes = []
        
        for voter_address in voter_addresses:
            result = service.create_and_sign_token(
                voter_address=voter_address,
                election_id=election_id,
                org_id=org_id
            )
            results.append(result)
            tx_hashes.append(result["tx_hash"])
        
        return {
            "tokens_created": len(results),
            "election_id": election_id,
            "tx_hashes": tx_hashes,
            "tokens": results
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
