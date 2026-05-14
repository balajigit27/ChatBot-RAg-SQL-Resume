#!/bin/bash

# Database Initialization Script

set -e

echo "Initializing database..."

# Source environment variables
if [ -f ".env" ]; then
    export $(cat .env | grep -v '#' | xargs)
fi

# Run migrations and create tables
python -m app.db.init_db

echo "Database initialization completed!"

# Optional: Seed sample data
echo "Would you like to seed sample data? (y/n)"
read -r response

if [[ "$response" =~ ^[Yy]$ ]]; then
    python scripts/seed_data.py
    echo "Sample data seeded successfully!"
fi
