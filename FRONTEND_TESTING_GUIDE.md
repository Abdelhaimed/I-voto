# Frontend Testing Guide

## 🚀 **System Access**

- **Frontend URL**: `http://localhost:3000`
- **Backend API**: `http://localhost:8000`
- **Ganache Network**: `http://localhost:8545` (Chain ID: 1337)

## 🔐 **Authentication Methods**

### **1. MetaMask Authentication (SIWE)**

Connect with any of the Ganache accounts below using MetaMask.

### **2. Traditional Login**

Use email/password credentials below.

---

## 👥 **Test Users & Credentials**

### **Super Admin**

- **Email**: `admin@0x627306.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x627306090abab3a6e1400e9345bc60c78a8bef57`
- **Role**: Super Admin (Contract Owner)
- **Access**: Full system access

### **Organization Admins**

#### **Tech University Admin**

- **Email**: `sarah.johnson@techuni.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x821aea9a577a9b44299b9c15c88cf3087f3b5544`
- **Role**: Organization Admin
- **Organization**: Tech University
- **Access**: Manage Tech University elections and users

#### **Blockchain Corp Admin**

- **Email**: `james.wilson@blockchain.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x6330a553fc93768f612722bb8c2ec78ac90b3bbc`
- **Role**: Organization Admin
- **Organization**: Blockchain Corp
- **Access**: Manage Blockchain Corp elections and users

### **Candidates**

#### **Prof. Michael Chen**

- **Email**: `michael.chen@techuni.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x0d1d4e623d10f9fba5db95830f7d3839406c6af2`
- **Role**: Candidate
- **Organization**: Tech University
- **Election**: Student Council Election 2024

#### **Dr. Emily Rodriguez**

- **Email**: `emily.rodriguez@techuni.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x2932b7a2355d6fecc4b5c0b6bd44cc31df247a2e`
- **Role**: Candidate
- **Organization**: Tech University
- **Election**: Student Council Election 2024

### **Voters**

#### **Alex Thompson**

- **Email**: `alex.thompson@techuni.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x2191ef87e392377ec08e7c08eb105ef5448eced5`
- **Role**: Voter
- **Organization**: Tech University

#### **Lisa Wang**

- **Email**: `lisa.wang@techuni.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x0f4f2ac550a1b4e2280d04c21cea7ebd822934b5`
- **Role**: Voter
- **Organization**: Tech University

#### **Maria Garcia**

- **Email**: `maria.garcia@blockchain.com`
- **Password**: `N/A` (SIWE only)
- **MetaMask Address**: `0x5aeda56215b167893e80b4fe645ba6d5bab767de`
- **Role**: Voter
- **Organization**: Blockchain Corp

### **Traditional Login Users** (Password Authentication)

#### **Test User**

- **Email**: `test@example.com`
- **Password**: `password123`
- **Role**: Voter
- **Access**: Basic voter functionality

---

## 🏢 **Organizations**

### **Tech University**

- **Name**: Tech University
- **Address**: `0xf17f52151ebef6c7334fad080c5704d77216b732`
- **Description**: Leading technology university for blockchain research
- **Users**: 5 (1 admin, 2 candidates, 2 voters)

### **Blockchain Corp**

- **Name**: Blockchain Corp
- **Address**: `0xc5fdf4076b8f3a5357c5e395ab970b5b54098fef`
- **Description**: Innovative blockchain solutions company
- **Users**: 2 (1 admin, 1 voter)

---

## 🗳️ **Elections**

### **Student Council Election 2024**

- **Organization**: Tech University
- **Start Time**: 1 hour from creation
- **End Time**: 7 days from creation
- **Candidates**: Prof. Michael Chen, Dr. Emily Rodriguez
- **Status**: Active

### **Board of Directors Election**

- **Organization**: Blockchain Corp
- **Start Time**: 2 hours from creation
- **End Time**: 14 days from creation
- **Candidates**: None (can be added)
- **Status**: Active

---

## 🧪 **Testing Scenarios**

### **Scenario 1: MetaMask Login**

1. Open `http://localhost:3000/login.html`
2. Ensure MetaMask is connected to Ganache (Chain ID: 1337)
3. Click "Connect with MetaMask"
4. Sign the SIWE message
5. Should redirect to admin panel

### **Scenario 2: Traditional Login**

1. Open `http://localhost:3000/login.html`
2. Click "Admin Login" tab
3. Use `test@example.com` with password `password123`
4. Should redirect to admin panel
5. **Note**: SIWE users (with MetaMask addresses) cannot login with traditional password authentication

### **Scenario 3: Admin Panel Testing**

1. After login, verify you see:
   - **Dashboard**: Statistics showing 2 organizations, 2 elections, 2 candidates, 3 voters
   - **User Info**: Your email and role displayed
   - **Logout Button**: In the top-right corner
2. Test each section:
   - **Organizations**: View Tech University and Blockchain Corp
   - **Elections**: View both elections
   - **Candidates**: View Prof. Michael Chen and Dr. Emily Rodriguez
   - **Voters**: View all registered voters

### **Scenario 4: Logout Testing**

1. Click the "Logout" button in the admin panel
2. Should clear authentication data
3. Should redirect to login page
4. Try accessing admin panel directly - should redirect to login

---

## 🔧 **Ganache Accounts Reference**

| Account # | Address                                      | Balance | Role                            |
| --------- | -------------------------------------------- | ------- | ------------------------------- |
| 0         | `0x627306090abab3a6e1400e9345bc60c78a8bef57` | 100 ETH | Super Admin (Contract Owner)    |
| 1         | `0xf17f52151ebef6c7334fad080c5704d77216b732` | 100 ETH | Tech University                 |
| 2         | `0xc5fdf4076b8f3a5357c5e395ab970b5b54098fef` | 100 ETH | Blockchain Corp                 |
| 3         | `0x821aea9a577a9b44299b9c15c88cf3087f3b5544` | 100 ETH | Dr. Sarah Johnson (Org Admin)   |
| 4         | `0x0d1d4e623d10f9fba5db95830f7d3839406c6af2` | 100 ETH | Prof. Michael Chen (Candidate)  |
| 5         | `0x2932b7a2355d6fecc4b5c0b6bd44cc31df247a2e` | 100 ETH | Dr. Emily Rodriguez (Candidate) |
| 6         | `0x2191ef87e392377ec08e7c08eb105ef5448eced5` | 100 ETH | Alex Thompson (Voter)           |
| 7         | `0x0f4f2ac550a1b4e2280d04c21cea7ebd822934b5` | 100 ETH | Lisa Wang (Voter)               |
| 8         | `0x6330a553fc93768f612722bb8c2ec78ac90b3bbc` | 100 ETH | James Wilson (Org Admin)        |
| 9         | `0x5aeda56215b167893e80b4fe645ba6d5bab767de` | 100 ETH | Maria Garcia (Voter)            |

---

## 🚨 **Troubleshooting**

### **MetaMask Issues**

- Ensure MetaMask is connected to Ganache
- Check Chain ID is 1337 (0x539 in hex)
- Make sure you're using the correct account

### **Login Issues**

- For traditional login, any password works for SIWE users
- Check browser console for error messages
- Ensure backend is running on port 8000

### **Admin Panel Issues**

- Verify you're logged in (check for user info display)
- Check if data is loading (should see statistics)
- Try refreshing the page

### **Logout Issues**

- Check if localStorage is cleared
- Verify redirect to login page
- Try accessing admin panel directly after logout

---

## 📱 **Quick Test Checklist**

- [ ] Frontend loads at `http://localhost:3000`
- [ ] Login page shows both MetaMask and Admin Login tabs
- [ ] MetaMask login works with any Ganache account
- [ ] Traditional login works with any email/password
- [ ] Admin panel shows real data (2 orgs, 2 elections, 2 candidates, 3 voters)
- [ ] User info displays correctly
- [ ] Logout button works and clears session
- [ ] All navigation sections load data
- [ ] Responsive design works on mobile

---

## 🎯 **Expected Results**

After successful testing, you should see:

- **Complete authentication flow** working for both methods
- **Real data** from the seeded database
- **Proper role-based access** for different user types
- **Functional logout** that clears session
- **Responsive admin interface** with all CRUD sections
- **Blockchain integration** with real Ganache accounts

The system is now fully functional and ready for development and testing! 🎉
