"""
Seed sample data into the database
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import SessionLocal, init_db
from app.models import User, KnowledgeBase, Document
from app.core.security import get_password_hash
from datetime import datetime

def seed_data():
    """Seed sample data"""
    
    # Initialize database
    init_db()
    
    db = SessionLocal()
    
    try:
        # Create sample users
        print("Creating sample users...")
        user1 = User(
            username="demo_user",
            email="demo@example.com",
            full_name="Demo User",
            hashed_password=get_password_hash("DemoPassword123!"),
            is_active=True,
        )
        
        user2 = User(
            username="admin_user",
            email="admin@example.com",
            full_name="Admin User",
            hashed_password=get_password_hash("AdminPassword123!"),
            is_active=True,
            is_superuser=True,
        )
        
        db.add_all([user1, user2])
        db.flush()
        
        # Create sample knowledge base
        print("Creating sample knowledge base...")
        kb = KnowledgeBase(
            creator_id=user1.id,
            name="Company Documentation",
            description="Internal company documentation and policies",
            is_public=False,
        )
        db.add(kb)
        db.flush()
        
        db.commit()
        print("✓ Sample data seeded successfully!")
        print(f"  - Created user: demo_user (password: DemoPassword123!)")
        print(f"  - Created admin: admin_user (password: AdminPassword123!)")
        print(f"  - Created knowledge base: Company Documentation")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error seeding data: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
