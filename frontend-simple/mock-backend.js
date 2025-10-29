const express = require('express');
const cors = require('cors');

const app = express();
const PORT = 8001;

// Middleware
app.use(cors());
app.use(express.json());

// Mock data
const mockData = {
  organizations: [
    {
      id: 1,
      name: "Election Commission",
      description: "Official election commission",
      status: "active",
      created_at: new Date().toISOString()
    },
    {
      id: 2,
      name: "University Senate",
      description: "University governance body",
      status: "active",
      created_at: new Date().toISOString()
    }
  ],
  elections: [
    {
      id: 1,
      title: "Student Council Election 2024",
      description: "Annual student council election",
      status: "active",
      start_date: new Date().toISOString(),
      end_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString()
    },
    {
      id: 2,
      title: "Faculty Senate Election",
      description: "Faculty representative election",
      status: "pending",
      start_date: new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString(),
      end_date: new Date(Date.now() + 8 * 24 * 60 * 60 * 1000).toISOString()
    }
  ],
  candidates: [
    {
      id: 1,
      name: "John Doe",
      party: "Progressive Party",
      election_id: 1,
      status: "active"
    },
    {
      id: 2,
      name: "Jane Smith",
      party: "Unity Party",
      election_id: 1,
      status: "active"
    }
  ],
  voters: [
    {
      id: 1,
      name: "Alice Johnson",
      email: "alice@example.com",
      eth_address: "0x1234567890123456789012345678901234567890",
      status: "active"
    },
    {
      id: 2,
      name: "Bob Wilson",
      email: "bob@example.com",
      eth_address: "0x2345678901234567890123456789012345678901",
      status: "active"
    }
  ],
  votes: [
    {
      id: 1,
      voter_id: 1,
      election_id: 1,
      candidate_id: 1,
      created_at: new Date().toISOString(),
      status: "completed"
    }
  ]
};

// SIWE endpoints
app.post('/siwe/nonce', (req, res) => {
  const nonce = Math.random().toString(36).substring(2, 15);
  res.json({ nonce });
});

app.post('/siwe/verify', (req, res) => {
  const { address, message, signature } = req.body;
  
  // Mock verification - always return success
  const token = `jwt_token_${Date.now()}`;
  res.json({ 
    access_token: token,
    token_type: "bearer",
    expires_in: 3600
  });
});

// Auth endpoints
app.get('/auth/me', (req, res) => {
  const token = req.headers.authorization?.replace('Bearer ', '');
  if (!token) {
    return res.status(401).json({ error: 'Unauthorized' });
  }
  
  res.json({
    id: 1,
    name: "Admin User",
    email: "admin@zk-voto.com",
    role: "Administrator"
  });
});

// CRUD endpoints
app.get('/organizations', (req, res) => {
  res.json(mockData.organizations);
});

app.get('/elections', (req, res) => {
  res.json(mockData.elections);
});

app.get('/candidates', (req, res) => {
  res.json(mockData.candidates);
});

app.get('/voters', (req, res) => {
  res.json(mockData.voters);
});

app.get('/votes', (req, res) => {
  res.json(mockData.votes);
});

app.get('/election-results', (req, res) => {
  res.json([
    {
      election_id: 1,
      election_title: "Student Council Election 2024",
      total_votes: 150,
      candidates: [
        {
          name: "John Doe",
          votes: 85,
          percentage: 56.7
        },
        {
          name: "Jane Smith",
          votes: 65,
          percentage: 43.3
        }
      ]
    }
  ]);
});

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

// Start server
app.listen(PORT, () => {
  console.log(`🚀 Mock backend server running at http://localhost:${PORT}`);
  console.log(`📚 Available endpoints:`);
  console.log(`   - GET  /organizations`);
  console.log(`   - GET  /elections`);
  console.log(`   - GET  /candidates`);
  console.log(`   - GET  /voters`);
  console.log(`   - GET  /votes`);
  console.log(`   - GET  /election-results`);
  console.log(`   - POST /siwe/nonce`);
  console.log(`   - POST /siwe/verify`);
  console.log(`   - GET  /auth/me`);
});
