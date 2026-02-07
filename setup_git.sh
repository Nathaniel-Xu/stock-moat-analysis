#!/bin/bash

# 1. Initialize Git
echo "Initializing Git repository..."
git init

# 2. Add files (Respecting .gitignore)
echo "Adding files..."
git add .

# 3. Verify that data/ and outputs/ are excluded
echo "Checking status (Data and Outputs should NOT be listed)..."
git status

# 4. Commit
echo "Committing code..."
git commit -m "Initial commit: Stock Moat Analysis Agent"

# 5. Prompt for Remote URL
echo "--------------------------------------------------------"
echo "Git setup complete locally."
echo "To push to GitHub, create a new repository at https://github.com/new"
echo "Then, enter the Remote URL below (e.g., https://github.com/username/repo.git)"
read -p "Remote URL: " REMOTE_URL

if [ -n "$REMOTE_URL" ]; then
    git remote add origin "$REMOTE_URL"
    git branch -M main
    git push -u origin main
    echo "Pushed to GitHub successfully!"
else
    echo "No URL provided. You can push later using:"
    echo "  git remote add origin <YOUR_URL>"
    echo "  git branch -M main"
    echo "  git push -u origin main"
fi
