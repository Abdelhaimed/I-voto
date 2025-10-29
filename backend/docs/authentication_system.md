# Authentication System Documentation

## Overview

The ZK-Voto system implements a **dual authentication architecture** that supports both traditional username/password authentication and modern blockchain-based authentication using **Sign-In With Ethereum (SIWE)**. This hybrid approach provides flexibility for different user types while maintaining security and decentralization principles.

## Architecture

### Authentication Methods

1. **SIWE (Sign-In With Ethereum)** - Primary method for blockchain users
2. **Traditional Password Authentication** - Fallback method for non-crypto users
3. **JWT Token Management** - Unified token system for both methods
4. **Role-Based Access Control (RBAC)** - Multi-level authorization system

## Technical Implementation

### Core Technologies

- **FastAPI** - Web framework for API endpoints
- **JWT (JSON Web Tokens)** - Token-based authentication
- **bcrypt** - Password hashing for traditional auth
- **eth-account** - Ethereum signature verification
- **Web3.py** - Blockchain interaction
- **SQLAlchemy** - Database ORM
- **PostgreSQL** - Primary database

### Key Components

#### 1. Dual Authentication Service (`DualAuthService`)

**Location**: `backend/services/dual_auth_service.py`

The core service that handles both authentication methods:

```python
class DualAuthService:
    def create_access_token(self, user_id: int, auth_method: str, eth_address: Optional[str] = None) -> str
    def verify_token(self, token: str) -> UserClaims
    def authenticate_user(self, email: str, password: str) -> Optional[User]
    def verify_password(self, plain_password: str, hashed_password: str) -> bool
```

**Features**:

- Unified JWT token creation for both auth methods
- Password verification using bcrypt
- Token validation and claims extraction
- User role management integration

#### 2. SIWE Service (`SIWEService`)

**Location**: `backend/services/siwe_service.py`

Handles Sign-In With Ethereum authentication:

```python
class SIWEService:
    def parse_siwe_message(self, message: str) -> SIWEMessage
    def verify_siwe_message(self, message: str, signature: str, address: str) -> Dict[str, Any]
    def generate_siwe_message(self, address: str, nonce: str) -> str
```

**Features**:

- EIP-4361 compliant SIWE message parsing
- Cryptographic signature verification
- Nonce-based replay attack prevention
- Domain and chain ID validation

#### 3. Nonce Service (`NonceService`)

**Location**: `backend/services/nonce_service.py`

Manages cryptographic nonces for SIWE authentication:

```python
class NonceService:
    def generate_nonce(self) -> str
    def create_nonce(self) -> Nonce
    def validate_nonce(self, nonce_value: str) -> bool
    def use_nonce(self, nonce_value: str) -> bool
```

**Features**:

- Cryptographically secure nonce generation
- Time-based expiration (10 minutes)
- One-time use enforcement
- Automatic cleanup of expired nonces

#### 4. User Management Service (`UserManagementService`)

**Location**: `backend/services/user_management_service.py`

Comprehensive user and address management:

```python
class UserManagementService:
    def create_user_with_address(self, email: str, eth_address: str, user_type: UserType) -> User
    def get_user_by_address(self, eth_address: str) -> Optional[User]
    def get_user_roles_by_id(self, user_id: int) -> List[str]
    def make_user_org_admin(self, user_id: int, organization_id: int) -> UserAddress
```

**Features**:

- Multi-address user support
- Role-based access control
- Organization and election-specific permissions
- Address type management (PRIMARY, ADMIN, CANDIDATE, VOTER)

## Authentication Flow

### SIWE Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Frontend
    participant Backend
    participant MetaMask
    participant Blockchain

    Client->>Frontend: Click "Connect MetaMask"
    Frontend->>Backend: GET /auth/nonce
    Backend->>Backend: Generate nonce
    Backend-->>Frontend: Return nonce
    Frontend->>MetaMask: Request signature
    MetaMask->>Client: Show SIWE message
    Client->>MetaMask: Sign message
    MetaMask-->>Frontend: Return signature
    Frontend->>Backend: POST /auth/verify-siwe
    Backend->>Backend: Verify signature
    Backend->>Backend: Create/update user
    Backend->>Backend: Generate JWT token
    Backend-->>Frontend: Return JWT token
    Frontend->>Frontend: Store token
```

### Traditional Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Frontend
    participant Backend
    participant Database

    Client->>Frontend: Enter email/password
    Frontend->>Backend: POST /auth/login
    Backend->>Database: Query user by email
    Backend->>Backend: Verify password hash
    Backend->>Backend: Generate JWT token
    Backend-->>Frontend: Return JWT token
    Frontend->>Frontend: Store token
```

## API Endpoints

### Authentication Endpoints

#### SIWE Authentication

- **GET** `/auth/nonce` - Get nonce for SIWE authentication
- **POST** `/auth/verify-siwe` - Verify SIWE signature and authenticate

#### Traditional Authentication

- **POST** `/auth/login` - Login with email and password
- **POST** `/auth/register` - Register new user with password

### Request/Response Examples

#### Get Nonce

```http
GET /auth/nonce
```

**Response**:

```json
{
  "nonce": "ixxg2o1s3c0EMfja3Y2fLZS2aiCgOU3LfOt-6Vp4VM8",
  "expires_at": "2025-10-09T07:44:43.341Z"
}
```

#### Verify SIWE

```http
POST /auth/verify-siwe
Content-Type: application/json

{
  "message": "localhost:3000 wants you to sign in with your Ethereum account:\n0x627306090abab3a6e1400e9345bc60c78a8bef57\n\nWelcome to ZK-Voto - Secure Voting System\n\nURI: http://localhost:3000\nVersion: 1\nChain ID: 1337\nNonce: ixxg2o1s3c0EMfja3Y2fLZS2aiCgOU3LfOt-6Vp4VM8\nIssued At: 2025-10-09T07:39:43.341Z\nExpiration Time: 2025-10-09T07:44:43.341Z",
  "signature": "0x...",
  "address": "0x627306090abab3a6e1400e9345bc60c78a8bef57"
}
```

**Response**:

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "email": "user@example.com",
    "user_type": "voter",
    "roles": ["voter"],
    "eth_address": "0x627306090abab3a6e1400e9345bc60c78a8bef57"
  }
}
```

## JWT Token Structure

### Token Payload

```json
{
  "sub": "1", // User ID
  "auth_method": "siwe", // "siwe" or "password"
  "eth_address": "0x6273...", // Ethereum address (SIWE only)
  "roles": ["voter", "candidate"], // User roles
  "iat": 1696846783, // Issued at timestamp
  "exp": 1696848583 // Expiration timestamp
}
```

### Token Configuration

- **Algorithm**: HS256
- **Expiration**: 30 minutes (configurable)
- **Secret Key**: Environment variable `JWT_SECRET_KEY`
- **Issuer**: Backend service
- **Audience**: Frontend application

## Role-Based Access Control

### User Types

1. **SUPER_ADMIN** - System-wide administrative access
2. **ORG_ADMIN** - Organization-level administrative access
3. **CANDIDATE** - Can participate as election candidate
4. **VOTER** - Can vote in elections

### Address Types

1. **PRIMARY** - Main user address
2. **ADMIN** - Administrative address for organization
3. **CANDIDATE** - Candidate address for specific election
4. **VOTER** - Voting address for specific election

### Permission Matrix

| Role                    | Super Admin | Org Admin | Candidate | Voter |
| ----------------------- | ----------- | --------- | --------- | ----- |
| System Management       | ✅          | ❌        | ❌        | ❌    |
| Organization Management | ✅          | ✅        | ❌        | ❌    |
| Election Creation       | ✅          | ✅        | ❌        | ❌    |
| Candidate Registration  | ✅          | ✅        | ✅        | ❌    |
| Voting                  | ✅          | ✅        | ✅        | ✅    |

## Security Features

### SIWE Security

1. **Nonce-based Replay Protection**

   - Unique nonces for each authentication attempt
   - 10-minute expiration window
   - One-time use enforcement

2. **Cryptographic Verification**

   - ECDSA signature verification
   - Message integrity validation
   - Address ownership proof

3. **Domain Validation**
   - Domain whitelist enforcement
   - Chain ID verification
   - URI validation

### Traditional Auth Security

1. **Password Hashing**

   - bcrypt with salt
   - Configurable rounds
   - Protection against rainbow tables

2. **JWT Security**
   - HMAC-SHA256 signing
   - Short expiration times
   - Secure secret management

### General Security

1. **CORS Protection**

   - Configurable origins
   - Preflight request handling
   - Credential restrictions

2. **Rate Limiting**

   - Nonce generation limits
   - Authentication attempt throttling
   - IP-based restrictions

3. **Input Validation**
   - Pydantic schema validation
   - SQL injection prevention
   - XSS protection

## Database Schema

### Core Tables

#### Users Table

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255),
    user_type VARCHAR(50) NOT NULL,
    person_id INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### User Addresses Table

```sql
CREATE TABLE user_addresses (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    eth_address VARCHAR(42) NOT NULL,
    address_type VARCHAR(50) NOT NULL,
    organization_id INTEGER,
    election_id INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### Nonces Table

```sql
CREATE TABLE nonces (
    id SERIAL PRIMARY KEY,
    nonce VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    used BOOLEAN DEFAULT FALSE,
    used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Configuration

### Environment Variables

```bash
# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# SIWE Configuration
SIWE_DOMAIN=localhost:3000
SIWE_URI=http://localhost:3000
SIWE_STATEMENT=Sign in with Ethereum to the app.
SIWE_CHAIN_ID=1337

# Database Configuration
DB_USER=root
DB_PASSWORD=hama123*
DB_HOST=db
DB_PORT=5432
DB_NAME=ivoto

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## Frontend Integration

The ZK-Voto system provides two frontend implementations that demonstrate different approaches to integrating with the dual authentication system:

### 1. SvelteKit Frontend (`frontend/`)

**Technology Stack**: SvelteKit, TypeScript, Ethers.js

#### Authentication Store (`frontend/src/lib/auth.ts`)

The SvelteKit frontend uses a reactive authentication store built with Svelte stores:

```typescript
// Authentication state management
const initialState = {
  user: null,
  isAuthenticated: false,
  isLoading: true,
};

function createAuthStore() {
  const { subscribe, set, update } = writable(initialState);

  return {
    subscribe,
    async init() {
      // Initialize authentication state on app load
      if (api.isAuthenticated()) {
        const response = await api.getCurrentUser();
        if (response.data) {
          update((state) => ({
            ...state,
            user: response.data,
            isAuthenticated: true,
            isLoading: false,
          }));
        }
      }
    },
    async login(user: User, token: string) {
      api.setToken(token);
      update((state) => ({
        ...state,
        user,
        isAuthenticated: true,
        isLoading: false,
      }));
    },
    async logout() {
      await api.logout();
      update((state) => ({
        ...state,
        user: null,
        isAuthenticated: false,
        isLoading: false,
      }));
    },
  };
}
```

#### MetaMask Service (`frontend/src/lib/metamask.ts`)

Handles MetaMask integration with ethers.js:

```typescript
export class MetaMaskService {
  private provider: ethers.BrowserProvider | null = null;
  private signer: ethers.JsonRpcSigner | null = null;

  async connect(): Promise<string> {
    if (!window.ethereum) {
      throw new Error("MetaMask is not installed");
    }

    // Request account access
    const accounts = await window.ethereum.request({
      method: "eth_requestAccounts",
    });

    // Create provider and signer
    this.provider = new ethers.BrowserProvider(window.ethereum);
    this.signer = await this.provider.getSigner();

    return accounts[0];
  }

  async signMessage(message: string): Promise<string> {
    if (!this.signer) {
      throw new Error("Not connected to MetaMask");
    }
    return await this.signer.signMessage(message);
  }

  async createSiweMessage(
    address: string,
    domain: string,
    nonce: string,
    chainId: number
  ): Promise<string> {
    const now = new Date();
    const issuedAt = now.toISOString();
    const expirationTime = new Date(
      now.getTime() + 5 * 60 * 1000
    ).toISOString();

    return `${domain} wants you to sign in with your Ethereum account:
${address}

Welcome to ZK-Voto - Secure Voting System

URI: ${window.location.origin}
Version: 1
Chain ID: ${chainId}
Nonce: ${nonce}
Issued At: ${issuedAt}
Expiration Time: ${expirationTime}`;
  }
}
```

#### API Client (`frontend/src/lib/api.ts`)

Unified API client with JWT token management:

```typescript
class ApiClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
    if (browser) {
      this.token = localStorage.getItem("auth_token");
    }
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const headers: HeadersInit = {
      "Content-Type": "application/json",
      ...options.headers,
    };

    if (this.token) {
      headers.Authorization = `Bearer ${this.token}`;
    }

    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      ...options,
      headers,
    });

    return await response.json();
  }

  // SIWE Authentication
  async getNonce(): Promise<
    ApiResponse<{ nonce: string; expires_at: string }>
  > {
    return this.request("/api/siwe/nonce");
  }

  async verifySiwe(
    message: string,
    signature: string,
    address: string
  ): Promise<ApiResponse<AuthResponse>> {
    const response = await this.request<AuthResponse>("/api/siwe/verify", {
      method: "POST",
      body: JSON.stringify({ message, signature, address }),
    });

    if (response.data) {
      this.setToken(response.data.access_token);
    }

    return response;
  }

  async getCurrentUser(): Promise<ApiResponse<User>> {
    return this.request("/api/siwe/me");
  }

  // Token management
  setToken(token: string): void {
    this.token = token;
    if (browser) {
      localStorage.setItem("auth_token", token);
    }
  }

  clearToken(): void {
    this.token = null;
    if (browser) {
      localStorage.removeItem("auth_token");
    }
  }

  isAuthenticated(): boolean {
    return !!this.token;
  }
}
```

### 2. Simple HTML Frontend (`frontend-simple/`)

**Technology Stack**: Vanilla HTML, CSS, JavaScript

#### Complete SIWE Authentication Flow

The simple frontend demonstrates a complete SIWE authentication implementation:

```javascript
// MetaMask connection and SIWE authentication
async function connectMetaMask() {
  try {
    // Check if MetaMask is installed
    if (typeof window.ethereum === "undefined") {
      throw new Error(
        "MetaMask is not installed. Please install MetaMask to continue."
      );
    }

    // Request account access
    const accounts = await window.ethereum.request({
      method: "eth_requestAccounts",
    });

    if (accounts.length === 0) {
      throw new Error(
        "No accounts found. Please connect an account in MetaMask."
      );
    }

    userAddress = accounts[0];
    console.log("Connected account:", userAddress);

    // Get chain ID
    const chainId = await window.ethereum.request({
      method: "eth_chainId",
    });
    console.log("Chain ID:", chainId);

    // Check if connected to correct network (Ganache: 1337 = 0x539)
    if (chainId !== "0x539") {
      throw new Error("Please switch to Ganache network (Chain ID: 1337)");
    }

    // Perform SIWE authentication
    await performSIWE();

    // Update UI and redirect
    isConnected = true;
    setTimeout(() => {
      window.location.href = "admin.html";
    }, 2000);
  } catch (error) {
    console.error("Connection error:", error);
    // Handle error display
  }
}

// SIWE Authentication Process
async function performSIWE() {
  try {
    // Step 1: Get nonce from backend
    const nonceResponse = await fetch(`${UNIFIED_AUTH_BASE}/siwe/nonce`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    });

    if (!nonceResponse.ok) {
      throw new Error("Failed to get nonce from server");
    }

    const { nonce } = await nonceResponse.json();
    console.log("Received nonce:", nonce);

    // Step 2: Create SIWE message
    const domain = "localhost:8000";
    const message = `${domain} wants you to sign in with your Ethereum account:
${userAddress}

Welcome to ZK-Voto - Secure Voting System

URI: http://localhost:8000
Version: 1
Chain ID: 1337
Nonce: ${nonce}
Issued At: ${new Date().toISOString()}
Expiration Time: ${new Date(Date.now() + 5 * 60 * 1000).toISOString()}`;

    console.log("SIWE Message:", message);

    // Step 3: Sign message with MetaMask
    const signature = await window.ethereum.request({
      method: "personal_sign",
      params: [message, userAddress],
    });

    console.log("Signature:", signature);

    // Step 4: Verify signature with backend
    const verifyResponse = await fetch(`${UNIFIED_AUTH_BASE}/siwe/verify`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        address: userAddress,
        message: message,
        signature: signature,
      }),
    });

    if (!verifyResponse.ok) {
      throw new Error("Failed to verify signature");
    }

    const { access_token } = await verifyResponse.json();
    userToken = access_token;
    localStorage.setItem("adminToken", access_token);
    console.log("Authentication successful, token received");
  } catch (error) {
    console.error("SIWE authentication error:", error);
    throw error;
  }
}
```

#### Traditional Authentication Implementation

```javascript
// Admin login with email/password
async function handleAdminLogin(event) {
  event.preventDefault();

  const email = document.getElementById("adminEmail").value;
  const password = document.getElementById("adminPassword").value;

  try {
    // Use unified authentication API
    const response = await fetch(`${UNIFIED_AUTH_BASE}/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email: email,
        password: password,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "Login failed");
    }

    const data = await response.json();

    // Store authentication data
    localStorage.setItem("adminToken", data.access_token);
    localStorage.setItem(
      "adminUser",
      JSON.stringify({
        id: data.user_id,
        email: data.email,
        user_type: data.user_type,
      })
    );

    // Redirect to admin panel
    setTimeout(() => {
      window.location.href = "admin.html";
    }, 1500);
  } catch (error) {
    console.error("Admin login error:", error);
    // Handle error display
  }
}
```

## Frontend Architecture Patterns

### 1. State Management

#### SvelteKit Approach

- **Reactive Stores**: Uses Svelte's writable stores for authentication state
- **Global State**: Authentication state is accessible throughout the application
- **Automatic Updates**: UI automatically updates when authentication state changes

#### Simple HTML Approach

- **Global Variables**: Uses JavaScript global variables for state
- **Manual Updates**: Requires manual DOM manipulation for UI updates
- **Local Storage**: Persists authentication tokens in localStorage

### 2. Token Management

Both frontends implement similar token management patterns:

```javascript
// Token storage and retrieval
const token = localStorage.getItem("auth_token");

// Token inclusion in API requests
headers.Authorization = `Bearer ${token}`;

// Token cleanup on logout
localStorage.removeItem("auth_token");
```

### 3. Error Handling

#### Comprehensive Error Handling

```javascript
try {
  // Authentication attempt
  const response = await fetch("/api/auth/siwe/verify", {
    method: "POST",
    body: JSON.stringify({ message, signature, address }),
  });

  if (!response.ok) {
    const errorData = await response.json();
    throw new Error(errorData.detail || "Authentication failed");
  }

  const data = await response.json();
  // Handle success
} catch (error) {
  console.error("Authentication error:", error);
  // Display user-friendly error message
  showError(error.message);
}
```

### 4. Network Configuration

#### MetaMask Network Setup

```javascript
// Check and switch to correct network
const chainId = await window.ethereum.request({
  method: "eth_chainId",
});

if (chainId !== "0x539") {
  // Ganache chain ID
  await window.ethereum.request({
    method: "wallet_switchEthereumChain",
    params: [{ chainId: "0x539" }],
  });
}
```

## Usage Examples

### Complete SIWE Authentication Flow

```javascript
// 1. Connect to MetaMask
const accounts = await window.ethereum.request({
  method: "eth_requestAccounts",
});
const userAddress = accounts[0];

// 2. Get nonce from backend
const nonceResponse = await fetch("/api/auth/siwe/nonce");
const { nonce } = await nonceResponse.json();

// 3. Create SIWE message
const message = `localhost:3000 wants you to sign in with your Ethereum account:
${userAddress}

Welcome to ZK-Voto - Secure Voting System

URI: http://localhost:3000
Version: 1
Chain ID: 1337
Nonce: ${nonce}
Issued At: ${new Date().toISOString()}
Expiration Time: ${new Date(Date.now() + 5 * 60 * 1000).toISOString()}`;

// 4. Sign message with MetaMask
const signature = await window.ethereum.request({
  method: "personal_sign",
  params: [message, userAddress],
});

// 5. Verify signature with backend
const authResponse = await fetch("/api/auth/siwe/verify", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    message,
    signature,
    address: userAddress,
  }),
});

const { access_token } = await authResponse.json();

// 6. Store token and update UI
localStorage.setItem("auth_token", access_token);
updateAuthenticationState(true, userData);
```

### Traditional Authentication Flow

```javascript
// Login with email and password
const loginResponse = await fetch("/api/auth/login", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    email: "user@example.com",
    password: "password123",
  }),
});

const { access_token, user } = await loginResponse.json();

// Store token and user data
localStorage.setItem("auth_token", access_token);
localStorage.setItem("user_data", JSON.stringify(user));
updateAuthenticationState(true, user);
```

### Backend Usage

#### Protected Endpoints

```python
from dependencies.unified_auth import get_current_user, require_voter

@app.get("/protected")
async def protected_endpoint(user: dict = Depends(get_current_user)):
    return {"message": f"Hello {user['email']}"}

@app.get("/vote")
async def vote_endpoint(user: dict = Depends(require_voter)):
    return {"message": "Voting access granted"}
```

## Testing

### Test Configuration

The system includes comprehensive test suites for both authentication methods:

- **Unit Tests**: Individual service testing
- **Integration Tests**: End-to-end authentication flows
- **Security Tests**: Penetration testing scenarios

### Test Commands

```bash
# Run all authentication tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# Run specific test suites
pytest tests/test_siwe_auth.py -v
pytest tests/test_traditional_auth.py -v
pytest tests/test_jwt_tokens.py -v
```

## Troubleshooting

### Common Issues

1. **MetaMask Connection Issues**

   - Verify Ganache network configuration
   - Check Chain ID (1337 for local development)
   - Ensure RPC URL is accessible

2. **JWT Token Expiration**

   - Check token expiration time
   - Implement token refresh mechanism
   - Verify JWT secret key configuration

3. **Nonce Validation Errors**

   - Check nonce expiration (10 minutes)
   - Verify nonce hasn't been used
   - Ensure proper nonce generation

4. **Signature Verification Failures**
   - Verify message format compliance
   - Check domain and URI configuration
   - Ensure proper address formatting

### Debug Endpoints

- **GET** `/auth/debug/token` - Decode and validate JWT token
- **GET** `/auth/debug/user` - Get current user information
- **GET** `/auth/debug/nonces` - List active nonces

## Best Practices

### Security

1. **Use HTTPS in Production**
2. **Rotate JWT Secret Keys Regularly**
3. **Implement Rate Limiting**
4. **Monitor Authentication Attempts**
5. **Use Strong Password Policies**

### Development

1. **Test Both Authentication Methods**
2. **Implement Proper Error Handling**
3. **Use Environment Variables for Configuration**
4. **Follow OWASP Security Guidelines**
5. **Implement Comprehensive Logging**

## Future Enhancements

1. **Multi-Factor Authentication (MFA)**
2. **Social Login Integration**
3. **Hardware Wallet Support**
4. **Biometric Authentication**
5. **Zero-Knowledge Proof Integration**

---

_This documentation covers the complete authentication system implementation in the ZK-Voto project. For additional support or questions, please refer to the API documentation or contact the development team._
