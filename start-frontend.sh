#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  echo "❌ .venv not found in chatbot-demo-frontend"
  echo "Create it first with: python -m venv .venv"
  exit 1
fi

source .venv/bin/activate

echo "🎨 Starting Streamlit Frontend..."
streamlit run app.py