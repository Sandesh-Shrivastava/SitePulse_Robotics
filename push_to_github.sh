#!/bin/bash
# SitePulse-Robotics — GitHub Deployment Script

# 1. Initialize Git
echo "Initializing Git..."
git init

# 2. Add files
echo "Staging files..."
git add .

# 3. Create initial commit
echo "Creating initial commit..."
git commit -m "feat: initialize SitePulse-Robotics fleet management platform"

# 4. Set branch and remote
echo "Setting branch to main and adding remote..."
git branch -M main
git remote add origin https://github.com/Sandesh-Shrivastava/SitePulse_Robotics.git

# 5. Push
echo "Pushing to GitHub..."
git push -u origin main

echo "Done! Check your repository: https://github.com/Sandesh-Shrivastava/sitepulse-robotics"
