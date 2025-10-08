import os
from pathlib import Path
import PyPDF2
import docx
from app import app, db, Law

class DocumentProcessor:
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
    
    def extract_text_from_txt(self, txt_path):
        """Extract text from TXT file"""
        try:
            with open(txt_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error extracting TXT {txt_path}: {e}")
            return None
    
    def extract_text_from_file(self, file_path):
        """Extract text from any supported file format"""
        file_path = Path(file_path)
        extension = file_path.suffix.lower()
        
        if extension == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif extension in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path)
        elif extension == '.txt':
            return self.extract_text_from_txt(file_path)
        else:
            print(f"Unsupported file format: {extension}")
            return None
    
    def parse_law_code_from_filename(self, filename):
        """Extract law code from filename"""
        # Remove extension
        name = Path(filename).stem
        
        # Look for patterns like PD 1096, BP 344, RA 9184, etc.
        import re
        
        # Try different patterns
        patterns = [
            r'([A-Z]{2})\s*(\d+)',  # PD 1096, BP 344
            r'([A-Z]{2})_(\d+)',    # PD_1096, BP_344
            r'([A-Z]{2})-(\d+)',    # PD-1096, BP-344
        ]
        
        for pattern in patterns:
            match = re.search(pattern, name)
            if match:
                prefix = match.group(1)
                number = match.group(2)
                return f"{prefix} {number}"
        
        # Fallback: try to extract from the beginning
        parts = name.split('_')
        if len(parts) >= 2:
            return f"{parts[0]} {parts[1]}"
        
        return "Unknown Code"
    
    def parse_law_title_from_filename(self, filename):
        """Extract law title from filename"""
        name = Path(filename).stem
        
        # Remove code part and clean up
        import re
        # Remove code pattern
        name = re.sub(r'[A-Z]{2}[\s_-]*\d+[\s_-]*', '', name)
        # Replace underscores and dashes with spaces
        name = name.replace('_', ' ').replace('-', ' ')
        # Clean up multiple spaces
        name = ' '.join(name.split())
        # Capitalize words
        name = ' '.join(word.capitalize() for word in name.split())
        
        return name if name else "Untitled Law"
    
    def determine_category_from_filename(self, filename):
        """Determine category based on filename"""
        name = filename.lower()
        
        if any(keyword in name for keyword in ['building', 'nbcp', 'accessibility', 'fire', 'sanitation']):
            return 'Building Laws'
        elif any(keyword in name for keyword in ['construction', 'procurement', 'contractor', 'ciap', 'irr']):
            return 'Construction Laws'
        elif any(keyword in name for keyword in ['climate', 'green', 'sustainable', 'energy', 'greening']):
            return 'Climate Policies'
        elif any(keyword in name for keyword in ['cultural', 'heritage', 'museum', 'indigenous']):
            return 'Cultural Heritage'
        else:
            return 'Other'
    
    def save_processed_text(self, filename, text):
        """Save processed text to processed directory"""
        processed_file = self.processed_dir / f"{Path(filename).stem}.txt"
        try:
            with open(processed_file, 'w', encoding='utf-8') as f:
                f.write(text)
            return str(processed_file)
        except Exception as e:
            print(f"Error saving processed text: {e}")
            return None
    
    def add_law_to_database(self, filename, text, processed_file_path):
        """Add law to database using Flask-SQLAlchemy"""
        try:
            # Extract law information
            code = self.parse_law_code_from_filename(filename)
            title = self.parse_law_title_from_filename(filename)
            category = self.determine_category_from_filename(filename)
            
            # Check if law already exists
            existing_law = Law.query.filter_by(code=code).first()
            
            if existing_law:
                # Update existing law
                existing_law.title = title
                existing_law.category = category
                existing_law.content = text
                existing_law.description = f"Processed from {filename}"
                law_id = existing_law.id
            else:
                # Create new law
                new_law = Law(
                    title=title,
                    code=code,
                    category=category,
                    content=text,
                    description=f"Processed from {filename}"
                )
                db.session.add(new_law)
                law_id = new_law.id
            
            db.session.commit()
            print(f"Added/Updated law: {code} - {title}")
            return law_id
            
        except Exception as e:
            print(f"Error adding law to database: {e}")
            db.session.rollback()
            return None
    
    def process_all_documents(self):
        """Process all documents in the raw directory"""
        if not self.raw_dir.exists():
            print(f"Raw documents directory not found: {self.raw_dir}")
            return
        
        files = list(self.raw_dir.glob('*'))
        if not files:
            print(f"No documents found in {self.raw_dir}")
            print("Please add your PDF, DOCX, or TXT files to the documents/raw/ directory")
            return
        
        print(f"Found {len(files)} documents to process...")
        
        processed_count = 0
        for file_path in files:
            if file_path.is_file() and not file_path.name.endswith('.crdownload'):
                print(f"\nProcessing: {file_path.name}")
                
                # Extract text
                text = self.extract_text_from_file(file_path)
                if not text:
                    print(f"Failed to extract text from {file_path.name}")
                    continue
                
                # Save processed text
                processed_file = self.save_processed_text(file_path.name, text)
                if not processed_file:
                    print(f"Failed to save processed text for {file_path.name}")
                    continue
                
                # Add to database
                law_id = self.add_law_to_database(file_path.name, text, processed_file)
                if law_id:
                    processed_count += 1
                    print(f"Successfully processed {file_path.name}")
                else:
                    print(f"Failed to add {file_path.name} to database")
        
        print(f"\nProcessing complete! {processed_count}/{len(files)} documents processed successfully.")
        
        if processed_count > 0:
            print("\nNext steps:")
            print("1. Run the Flask application: python app.py")
            print("2. Open your browser: http://localhost:5000")
            print("3. Check the Laws Database page to see your processed documents")
            print("4. Try the AI Chat feature (will be enhanced with AI integration)")

def main():
    print("Arki AI Document Processor")
    print("=" * 50)
    
    with app.app_context():
        processor = DocumentProcessor()
        processor.process_all_documents()

if __name__ == "__main__":
    main()

