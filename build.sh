#!/usr/bin/env bash
# Exit on error
set -o errexit

# Install dependencies
pip install -r requirements.txt

# Download Spacy model
python -m spacy download fr_core_news_sm
