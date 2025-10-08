#!/usr/bin/env python3
"""
Flask-based Document Processor for Arki AI
Processes documents and adds them to the Flask database
"""
import os
import sys
from pathlib import Path
import PyPDF2
import docx
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')

# Add the current directory to Python path
sys.path.append('.')

# Import Flask app and models
from app import app, db, Law, Section

class FlaskDocumentProcessor:
    def __init__(self):
        self.documents_dir = Path('documents')
        self.raw_dir = self.documents_dir / 'raw'
        self.processed_dir = self.documents_dir / 'processed'
        
        # Ensure directories exist
        self.raw_dir.mkdir(exist_ok=True)
        self.processed_dir.mkdir(exist_ok=True)
    
    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            print(f"Error extracting PDF {pdf_path}: {e}")
            return None
    
    def extract_text_from_docx(self, docx_path):
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(docx_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error extracting DOCX {docx_path}: {e}")
            return None
    
    def extract_text_from_file(self, file_path):
        """Extract text from file based on extension"""
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_path.suffix.lower() == '.docx':
            return self.extract_text_from_docx(file_path)
        else:
            print(f"Unsupported file type: {file_path.suffix}")
            return None
    
    def parse_law_code(self, filename):
        """Extract law code from filename"""
        filename = filename.upper()
        
        # Common law codes
        law_codes = {
            'PD 1096': ['PD 1096', 'NBCP', 'NATIONAL BUILDING CODE'],
            'BP 344': ['BP 344', 'ACCESSIBILITY LAW'],
            'PD 1185': ['PD 1185', 'FIRE CODE'],
            'PD 856': ['PD 856', 'SANITATION CODE'],
            'PD 957': ['PD 957', 'SUBDIVISION', 'CONDOMINIUM'],
            'RA 9266': ['RA 9266', 'ARCHITECTURE LAW', 'ARCHITECTURE ACT'],
            'RA 10066': ['RA 10066', 'CULTURAL HERITAGE'],
            'RA 4566': ['RA 4566', 'CONTRACTORS LICENSE'],
            'RA 9184': ['RA 9184', 'GOVERNMENT PROCUREMENT'],
            'RA 9285': ['RA 9285', 'ALTERNATIVE DISPUTE'],
            'RA 9514': ['RA 9514', 'REVISED FIRE CODE'],
            'RA 8371': ['RA 8371', 'INDIGENOUS PEOPLES'],
            'EO 26': ['EO 26', 'NATIONAL GREENING'],
            'EO 193': ['EO 193', 'ENHANCED GREENING'],
            'EO 133': ['EO 133'],
            'EO 43': ['EO 43', 'CABINET CLUSTER'],
            'EO 24': ['EO 24', 'CABINET CLUSTER'],
            'PRESIDENTIAL DECREE 374': ['PD 374', 'PRESIDENTIAL DECREE 374'],
            'NATIONAL MUSEUM ACT': ['NATIONAL MUSEUM ACT', 'RA 4846'],
            'UAP DOCUMENT 301': ['UAP DOCUMENT 301', 'GENERAL CONDITIONS'],
            'SPP': ['SPP', 'STANDARDS OF PROFESSIONAL PRACTICE'],
            'ARCHITECTS NATIONAL CODE': ['ARCHITECTS NATIONAL CODE', 'NATIONAL CODE']
        }
        
        for code, keywords in law_codes.items():
            if any(keyword in filename for keyword in keywords):
                return code
        
        # If no specific code found, try to extract from filename
        if 'PD' in filename:
            import re
            pd_match = re.search(r'PD\s*(\d+)', filename)
            if pd_match:
                return f"PD {pd_match.group(1)}"
        
        if 'RA' in filename:
            import re
            ra_match = re.search(r'RA\s*(\d+)', filename)
            if ra_match:
                return f"RA {ra_match.group(1)}"
        
        if 'BP' in filename:
            import re
            bp_match = re.search(r'BP\s*(\d+)', filename)
            if bp_match:
                return f"BP {bp_match.group(1)}"
        
        return "UNKNOWN"
    
    def determine_category(self, filename, law_code):
        """Determine the category of the law"""
        filename = filename.upper()
        law_code = law_code.upper()
        
        if any(keyword in filename for keyword in ['BUILDING', 'CONSTRUCTION', 'NBCP', 'PD 1096']):
            return 'Building Laws'
        elif any(keyword in filename for keyword in ['FIRE', 'PD 1185', 'RA 9514']):
            return 'Fire Safety Laws'
        elif any(keyword in filename for keyword in ['ACCESSIBILITY', 'BP 344']):
            return 'Accessibility Laws'
        elif any(keyword in filename for keyword in ['SANITATION', 'PD 856']):
            return 'Health & Sanitation Laws'
        elif any(keyword in filename for keyword in ['ARCHITECTURE', 'RA 9266', 'SPP', 'UAP']):
            return 'Professional Practice Laws'
        elif any(keyword in filename for keyword in ['CULTURAL', 'HERITAGE', 'RA 10066', 'MUSEUM']):
            return 'Cultural Heritage Laws'
        elif any(keyword in filename for keyword in ['PROCUREMENT', 'RA 9184']):
            return 'Government Procurement Laws'
        elif any(keyword in filename for keyword in ['CONTRACTOR', 'RA 4566']):
            return 'Contractor Laws'
        elif any(keyword in filename for keyword in ['SUBDIVISION', 'CONDOMINIUM', 'PD 957']):
            return 'Real Estate Laws'
        elif any(keyword in filename for keyword in ['CLIMATE', 'GREENING', 'SUSTAINABLE']):
            return 'Environmental Laws'
        elif any(keyword in filename for keyword in ['INDIGENOUS', 'RA 8371']):
            return 'Indigenous Rights Laws'
        else:
            return 'General Laws'
    
    def process_document(self, file_path):
        """Process a single document"""
        file_path = Path(file_path)
        filename = file_path.name
        
        print(f"Processing: {filename}")
        
        # Extract text
        text = self.extract_text_from_file(file_path)
        if not text:
            print(f"Failed to extract text from {filename}")
            return False
        
        # Save processed text
        processed_file = self.processed_dir / f"{file_path.stem}.txt"
        with open(processed_file, 'w', encoding='utf-8') as f:
            f.write(text)
        
        # Parse law information
        law_code = self.parse_law_code(filename)
        category = self.determine_category(filename, law_code)
        
        # Create title from filename
        title = filename.replace('.pdf', '').replace('.docx', '').replace('_', ' ').replace('-', ' ')
        
        # Add to database
        try:
            with app.app_context():
                # Check if law already exists
                existing_law = Law.query.filter_by(code=law_code).first()
                if existing_law:
                    print(f"Law {law_code} already exists, updating...")
                    existing_law.title = title
                    existing_law.category = category
                    existing_law.description = f"Updated from {filename}"
                    existing_law.content = text[:1000] + "..." if len(text) > 1000 else text
                else:
                    # Create new law
                    law = Law(
                        title=title,
                        code=law_code,
                        category=category,
                        description=f"Processed from {filename}",
                        content=text[:1000] + "..." if len(text) > 1000 else text
                    )
                    db.session.add(law)
                
                db.session.commit()
                print(f"Successfully added {filename} to database")
                return True
                
        except Exception as e:
            print(f"Error adding law to database: {e}")
            try:
                db.session.rollback()
            except:
                pass
            return False
    
    def process_all_documents(self):
        """Process all documents in the raw directory"""
        print("Arki AI Flask Document Processor")
        print("=" * 50)
        
        # Get all files in raw directory
        raw_files = list(self.raw_dir.glob('*'))
        pdf_files = [f for f in raw_files if f.suffix.lower() == '.pdf']
        docx_files = [f for f in raw_files if f.suffix.lower() == '.docx']
        all_files = pdf_files + docx_files
        
        print(f"Found {len(all_files)} documents to process...")
        
        successful = 0
        failed = 0
        
        for file_path in all_files:
            if self.process_document(file_path):
                successful += 1
            else:
                failed += 1
        
        print(f"\nProcessing complete! {successful}/{len(all_files)} documents processed successfully.")
        if failed > 0:
            print(f"{failed} documents failed to process.")
        
        return successful, failed

if __name__ == "__main__":
    processor = FlaskDocumentProcessor()
    processor.process_all_documents()
