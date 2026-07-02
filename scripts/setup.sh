#!/bin/bash
set -e

# Colors
BLUE='\033[0;34m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${BLUE}Running TalentLens Monorepo Setup...${NC}"

# Root setup files
if [ ! -f .env ]; then
  echo -e "${BLUE}No root .env detected, copying from .env.example...${NC}"
  cp .env.example .env
fi

# Py setup
echo -e "${BLUE}Setting up Python 3 virtual environment...${NC}"
VENV_PATH=".venv"
if [[ "$PWD" == *:* ]]; then
  echo -e "${BLUE}Workspace path contains a colon. Creating virtualenv at absolute path ~/talentlens_venv to prevent venv limitations.${NC}"
  VENV_PATH="$HOME/talentlens_venv"
fi

# Select stable python distribution (prefer 3.11, then 3.10, then fallback to default python3)
PYTHON_EXE="python3"
if [ -x "/opt/homebrew/bin/python3.11" ]; then
  PYTHON_EXE="/opt/homebrew/bin/python3.11"
elif [ -x "/opt/homebrew/bin/python3.10" ]; then
  PYTHON_EXE="/opt/homebrew/bin/python3.10"
fi

echo -e "${BLUE}Using Python interpreter: $PYTHON_EXE ($($PYTHON_EXE --version))${NC}"

$PYTHON_EXE -m venv "$VENV_PATH"
source "$VENV_PATH/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .[dev]



# Frontend Node setup
echo -e "${BLUE}Setting up frontend modules...${NC}"
npm install
cd frontend
npm install
cd ..

echo -e "${GREEN}TalentLens bootstrap setup completed successfully!${NC}"
echo -e "${GREEN}You can run 'make dev' or './scripts/start-dev.sh' to start active server.${NC}"
