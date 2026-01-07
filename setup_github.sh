#!/bin/bash
# GitHub Repository Setup Script for Podcast Project

echo "🚀 Setting up GitHub repository for mypodcast..."

# Check if repository exists
echo "1. Please create a new repository at: https://github.com/new"
echo "   Repository name: mypododcast"
echo "   Description: A podcast generation system using Minimax API"
echo "   Make sure NOT to initialize with README, .gitignore, or license"
echo ""

# Add remote
echo "2. Adding remote origin..."
git remote add origin https://github.com/thebingx/mypodcast.git

# Rename branch
echo "3. Ensuring main branch..."
git branch -M main

# Push to GitHub
echo "4. Pushing code to GitHub..."
echo ""
echo "   Run this command after creating the repository:"
echo "   git push -u origin main"
echo ""
echo "   If you get an authentication error, you'll need to:"
echo "   - Use a GitHub Personal Access Token"
echo "   - Or install GitHub CLI: https://cli.github.com/"
echo ""
echo "✅ Repository setup complete!"
echo "📝 Next steps:"
echo "   1. Create the repository on GitHub"
echo "   2. Run: git push -u origin main"
echo "   3. Add your .env file with API credentials"
echo "   4. Update README.md with your repository URL"