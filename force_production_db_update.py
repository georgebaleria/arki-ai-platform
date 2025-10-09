#!/usr/bin/env python3
"""
Force Production Database Update
This script will force update the production database with all laws
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Law
from production_laws_data import get_production_laws

def force_update_production_database():
    """Force update production database with all laws"""
    with app.app_context():
        print("Force updating production database...")
        
        # Get all current laws
        current_laws = Law.query.all()
        print(f"Current laws in database: {len(current_laws)}")
        
        # Get production laws data
        production_laws = get_production_laws()
        print(f"Production laws data contains: {len(production_laws)} laws")
        
        # Clear existing laws
        print("Clearing existing laws...")
        Law.query.delete()
        db.session.commit()
        print("Existing laws cleared")
        
        # Add all production laws
        print("Adding production laws...")
        for law_data in production_laws:
            law = Law(
                title=law_data['title'],
                code=law_data['code'],
                category=law_data['category'],
                description=law_data['description'],
                content=law_data['content']
            )
            db.session.add(law)
        
        db.session.commit()
        print(f"Added {len(production_laws)} laws to database")
        
        # Verify the update
        total_laws = Law.query.count()
        print(f"Total laws in database after update: {total_laws}")
        
        # List all laws
        laws = Law.query.all()
        print("All laws in database:")
        for law in laws:
            print(f"- {law.code}: {law.title}")
        
        print("Production database force update completed successfully!")

if __name__ == "__main__":
    force_update_production_database()
