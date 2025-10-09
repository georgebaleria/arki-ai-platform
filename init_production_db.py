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
            print("No laws found, initializing with sample laws...")
            
            # Sample Philippine Architecture Laws
            sample_laws = [
                {
                    'title': 'National Building Code of the Philippines',
                    'code': 'PD 1096',
                    'category': 'Building Laws',
                    'description': 'The National Building Code of the Philippines establishes the minimum requirements for building design, construction, and maintenance.',
                    'content': 'The National Building Code of the Philippines (PD 1096) is the primary law governing building construction in the Philippines. It establishes minimum requirements for building design, construction, and maintenance to ensure public safety, health, and welfare.'
                },
                {
                    'title': 'Accessibility Law',
                    'code': 'BP 344',
                    'category': 'Accessibility Laws',
                    'description': 'An Act to Enhance the Mobility of Disabled Persons by Requiring Certain Buildings, Institutions, Establishments and Public Utilities to Install Facilities and Other Devices.',
                    'content': 'Batas Pambansa 344 (BP 344) requires certain buildings, institutions, establishments, and public utilities to install facilities and other devices to enhance the mobility of disabled persons.'
                },
                {
                    'title': 'Fire Code of the Philippines',
                    'code': 'PD 1185',
                    'category': 'Fire Safety Laws',
                    'description': 'The Fire Code of the Philippines establishes fire safety standards and requirements for buildings and structures.',
                    'content': 'Presidential Decree 1185 (PD 1185) establishes the Fire Code of the Philippines, which provides for fire safety standards and requirements for buildings and structures to prevent fire incidents and ensure public safety.'
                },
                {
                    'title': 'Sanitation Code of the Philippines',
                    'code': 'PD 856',
                    'category': 'Health and Sanitation Laws',
                    'description': 'The Sanitation Code of the Philippines establishes health and sanitation standards for buildings and establishments.',
                    'content': 'Presidential Decree 856 (PD 856) establishes the Sanitation Code of the Philippines, which provides for health and sanitation standards for buildings and establishments to protect public health.'
                },
                {
                    'title': 'Architecture Act of 2004',
                    'code': 'RA 9266',
                    'category': 'Professional Practice Laws',
                    'description': 'An Act Providing for a More Responsive and Comprehensive Regulation for the Registration, Licensing and Practice of Architecture.',
                    'content': 'Republic Act 9266 (RA 9266) provides for the regulation of the practice of architecture in the Philippines, including the registration, licensing, and practice of architects.'
                }
            ]
            
            # Insert sample laws
            for law_data in sample_laws:
                law = Law(
                    title=law_data['title'],
                    code=law_data['code'],
                    category=law_data['category'],
                    description=law_data['description'],
                    content=law_data['content']
                )
                db.session.add(law)
            
            db.session.commit()
            print(f"Inserted {len(sample_laws)} sample laws")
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
