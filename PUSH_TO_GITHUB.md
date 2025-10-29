# Push to GitHub Guide

## 📋 Steps to Push to GitHub

### Step 1: Create a GitHub Repository

1. Go to [GitHub.com](https://github.com)
2. Click the **"+"** icon in the top right
3. Select **"New repository"**
4. Fill in the details:
   - **Repository name**: `i-voto` (or your preferred name)
   - **Description**: "Blockchain-based anonymous voting system using Ethereum smart contracts and token-based authentication"
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click **"Create repository"**

### Step 2: Add GitHub Remote

After creating the repository, GitHub will show you the commands. Use one of these:

**If using HTTPS:**

```bash
git remote add origin https://github.com/YOUR_USERNAME/i-voto.git
```

**If using SSH:**

```bash
git remote add origin git@github.com:YOUR_USERNAME/i-voto.git
```

Replace `YOUR_USERNAME` with your GitHub username.

### Step 3: Verify Remote

```bash
git remote -v
```

You should see:

```
origin  https://github.com/YOUR_USERNAME/i-voto.git (fetch)
origin  https://github.com/YOUR_USERNAME/i-voto.git (push)
```

### Step 4: Push to GitHub

```bash
git branch -M main
git push -u origin main
```

If prompted for credentials:

- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (not your password)
  - Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
  - Generate new token with `repo` permissions
  - Use the token as password

### Step 5: Verify Upload

1. Go to your repository on GitHub
2. Refresh the page
3. You should see all your files

## 🔐 Security Notes

### Files NOT Included in Git (via .gitignore)

The following sensitive files are excluded:

- `docker.env` - Contains database passwords and private keys
- `*.log` - Log files
- `*.db` - Database files
- `database_backups/` - Database backups
- `node_modules/` - Dependencies
- Private keys and secrets

### Important: Before Pushing

⚠️ **Never commit these files:**

- Private keys (they're in `.gitignore` but double-check)
- Database passwords
- JWT secrets
- `.env` files with real credentials

✅ **Safe to commit:**

- `docker.env` - Only if it contains default/test values
- Source code
- Documentation
- Configuration templates

## 🚀 Quick Push Script

You can use this script to push (after creating the GitHub repo):

**Windows (PowerShell):**

```powershell
# Replace YOUR_USERNAME with your GitHub username
$GITHUB_USER = "YOUR_USERNAME"
$REPO_NAME = "i-voto"

git remote add origin https://github.com/$GITHUB_USER/$REPO_NAME.git
git branch -M main
git push -u origin main
```

**Linux/macOS:**

```bash
#!/bin/bash
# Replace YOUR_USERNAME with your GitHub username
GITHUB_USER="YOUR_USERNAME"
REPO_NAME="i-voto"

git remote add origin https://github.com/$GITHUB_USER/$REPO_NAME.git
git branch -M main
git push -u origin main
```

## 📝 Next Steps After Push

1. **Add repository description** on GitHub
2. **Add topics/tags**: `blockchain`, `ethereum`, `voting`, `smart-contracts`, `docker`, `python`, `fastapi`
3. **Update README** if needed
4. **Create releases** for version tags
5. **Set up GitHub Actions** for CI/CD (optional)

## 🔄 Future Updates

After the initial push, to update GitHub:

```bash
git add .
git commit -m "Your commit message"
git push
```

## ❓ Troubleshooting

### Error: "remote origin already exists"

```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/i-voto.git
```

### Error: "Authentication failed"

- Make sure you're using a Personal Access Token, not your password
- GitHub no longer accepts passwords for HTTPS

### Error: "Permission denied"

- Check you have write access to the repository
- Verify the repository URL is correct

### Error: "Large file detected"

If you get errors about large files:

```bash
# Remove large files from history (if needed)
git rm --cached <large-file>
git commit -m "Remove large file"
git push
```
