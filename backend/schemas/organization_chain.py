from pydantic import BaseModel, Field


class RegisterOrgOnChainRequest(BaseModel):
    org_address: str = Field(..., description="Ethereum address of the organization")


class RegisterOrgOnChainResponse(BaseModel):
    tx_hash: str


class GetOrgOnChainIdResponse(BaseModel):
    org_id: int


