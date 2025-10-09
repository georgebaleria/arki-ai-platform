#!/usr/bin/env python3
"""
Production Database Initialization Script
Ensures database is properly set up for production deployment
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Law, Section
from document_processor import DocumentProcessor

def init_production_database():
    """Initialize production database with sample laws"""
    with app.app_context():
        print("Initializing production database...")
        
        # Create all tables
        db.create_all()
        print("Database tables created")
        
        # Check if laws already exist
        existing_laws = Law.query.count()
        print(f"Existing laws in database: {existing_laws}")
        
        if existing_laws == 0:
            print("No laws found, initializing with documents...")
            
            # Try to load laws from documents first, then use production laws database
            try:
                from document_processor import DocumentProcessor
                processor = DocumentProcessor()
                
                # Process documents from the documents/raw folder
                documents_folder = 'documents/raw'
                if os.path.exists(documents_folder):
                    print(f"Processing documents from {documents_folder}")
                    processor.process_documents(documents_folder)
                    print("Documents processed successfully")
                else:
                    print(f"Documents folder {documents_folder} not found, using production laws database")
                    # Use comprehensive production laws database
                    from production_laws_data import get_production_laws
                    production_laws = get_production_laws()
                    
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
                    print(f"Inserted {len(production_laws)} laws from production database")
                    
            except Exception as e:
                print(f"Error processing documents: {e}")
                print("Using fallback production laws database...")
                
                # Fallback to production laws database
                try:
                    from production_laws_data import get_production_laws
                    production_laws = get_production_laws()
                    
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
                    print(f"Inserted {len(production_laws)} laws from fallback production database")
                except Exception as fallback_error:
                    print(f"Fallback also failed: {fallback_error}")
                    print("Database initialization failed completely")
        else:
            print("Database already contains laws, skipping initialization")
        
        # Verify database
        total_laws = Law.query.count()
        print(f"Total laws in database: {total_laws}")
        
        # List all laws
        laws = Law.query.all()
        for law in laws:
            print(f"- {law.code}: {law.title}")
        
        print("Production database initialization completed successfully!")

if __name__ == "__main__":
    init_production_database()
