# ZK-Voto Frontend

A SvelteKit frontend for the ZK-Voto secure voting system.

## Features

- **MetaMask Integration**: Connect wallet using SIWE (Sign-In with Ethereum)
- **Secure Voting**: Cast votes using vote tokens with blockchain verification
- **Real-time Results**: View election results with on-chain verification
- **Responsive Design**: Works on desktop and mobile devices

## Prerequisites

- Node.js 18+ 
- MetaMask browser extension
- Backend API running on `http://127.0.0.1:8000`
- Ganache running on `http://127.0.0.1:7545` (chain ID: 1337)

## Setup

1. Install dependencies:
```bash
npm install
```

2. Create environment file:
```bash
cp .env.example .env
```

3. Update `.env` with your configuration:
```
VITE_API_BASE=http://127.0.0.1:8000
VITE_CHAIN_ID=1337
```

4. Start development server:
```bash
npm run dev
```

5. Open `http://localhost:5173` in your browser

## Usage

1. **Connect Wallet**: Click "Connect Wallet" and sign in with MetaMask
2. **View Elections**: Browse available elections on the home page
3. **Cast Vote**: 
   - Click on an election to view details
   - Get a vote token
   - Distribute votes among candidates
   - Submit your vote
4. **View Results**: See real-time election results with blockchain verification

## Project Structure

```
frontend/
├── src/
│   ├── lib/
│   │   ├── components/     # Reusable UI components
│   │   ├── api.ts         # API client with JWT handling
│   │   ├── auth.ts        # Authentication store
│   │   └── metamask.ts    # MetaMask integration
│   ├── routes/
│   │   ├── +layout.svelte # Main layout
│   │   ├── +page.svelte   # Home page
│   │   ├── login/         # Login page
│   │   └── elections/[id]/ # Election details page
│   ├── app.html          # HTML template
│   └── app.css           # Global styles
├── package.json
└── vite.config.js
```

## Development

- **Hot Reload**: Changes are automatically reflected in the browser
- **TypeScript**: Full TypeScript support with type checking
- **ESLint**: Code linting and formatting
- **Responsive**: Mobile-first responsive design

## Building for Production

```bash
npm run build
```

The built files will be in the `build` directory.

## Troubleshooting

### MetaMask Connection Issues
- Ensure MetaMask is installed and unlocked
- Check that you're connected to the correct network (Ganache)
- Try refreshing the page and reconnecting

### API Connection Issues
- Verify the backend is running on the correct port
- Check the `VITE_API_BASE` environment variable
- Ensure CORS is properly configured in the backend

### Voting Issues
- Make sure you have a valid vote token
- Check that the election is still active
- Verify you haven't already voted in this election
