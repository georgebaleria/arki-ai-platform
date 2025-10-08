# Document Storage Structure

This directory contains all the legal documents for the Arki AI platform.

## Directory Structure

```
documents/
├── raw/           # Original documents (PDFs, Word files, etc.)
├── processed/     # Processed text files ready for AI
├── uploads/       # Temporary upload directory
└── README.md      # This file
```

## How to Add Documents

### Step 1: Save Your Documents
Place your digital documents in the `raw/` folder with descriptive names:

**Building Laws:**
- `PD_1096_National_Building_Code.pdf`
- `BP_344_Accessibility_Law.pdf`
- `PD_1185_Fire_Code.pdf`
- `PD_856_Sanitation_Code.pdf`
- `PD_957_HLURB.pdf`

**Construction Laws:**
- `RA_9184_Government_Procurement.pdf`
- `RA_9285_Alternative_Dispute_Resolution.pdf`
- `EO_1008_Construction_Industry_Authority.pdf`
- `PD_1746_CIAP.pdf`

**Climate Policies:**
- `Philippine_Green_Building_Code.pdf`
- `Climate_Risk_Management_Framework.pdf`
- `Sustainable_Finance_Policy.pdf`

**Cultural Heritage:**
- `RA_10066_National_Cultural_Heritage_Act.pdf`
- `RA_8371_Indigenous_Peoples_Rights_Act.pdf`
- `National_Museum_Act_1998.pdf`

### Step 2: Document Processing
The platform will automatically process these documents to:
- Extract text content
- Identify sections and subsections
- Create searchable database entries
- Generate AI-ready content

### Supported File Formats
- PDF (.pdf)
- Microsoft Word (.doc, .docx)
- Plain Text (.txt)
- Rich Text Format (.rtf)

### Naming Convention
Use this format: `[CODE]_[SHORT_TITLE].[extension]`

Examples:
- `PD_1096_National_Building_Code.pdf`
- `BP_344_Accessibility_Law.docx`
- `RA_10066_Cultural_Heritage_Act.pdf`

## Next Steps
1. Save your documents in the `raw/` folder
2. Run the document processing script
3. The platform will automatically populate the database
4. Start using the AI chat and quiz features!

