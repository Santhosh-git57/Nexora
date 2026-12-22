# NEXORA â€“ Resume Parsing Application

**Python Â· FastAPI Â· React Â· TypeScript Â· SQLite**

## 1. Project Overview

NEXORA is a web-based resume parsing application that automatically extracts and organizes candidate information from PDF and DOCX resumes.

The application provides a simple web interface for uploading resumes, processing candidate information, storing extracted data, and searching candidates based on skills.

## 2. Technology Stack

**Frontend**
- React
- TypeScript
- Vite
- Tailwind CSS

**Backend**
- Python 3.12
- FastAPI
- Uvicorn
- Pydantic

**Document Processing**
- PyMuPDF
- python-docx

**Database**
- SQLite

**Testing**
- Pytest

## 3. Main Features

### Resume Upload
- Supports PDF and DOCX formats.
- Validates file format and content.
- Maximum upload size of 10 MB.
- Generates unique resume IDs.
- Stores uploaded resumes.

### Resume Text Extraction
- Extracts text from PDF documents.
- Extracts text from DOCX documents.

### Resume Parsing
Extracts available candidate information, including:
- Name and contact information
- Skills
- Location
- Work experience
- Education
- Internship information
- Other supported resume details

### Duplicate Detection
- Detects exact duplicate files using SHA-256 hashing.
- Identifies existing candidates using available identity information.
- Rejects duplicate uploads with appropriate HTTP responses.

### Candidate Management
- Stores candidate information in SQLite.
- Retrieves candidate details.
- Lists stored candidates.
- Supports candidate deletion.
- Provides resume download functionality.

### Candidate Search
- Search candidates using keywords.
- Search candidates using skills.
- Supports multiple skill keywords.

### Frontend Integration
- Simple resume upload interface.
- Displays upload confirmation.
- Displays extracted candidate information.
- Shows skills, education, and internship details.

## 4. Project Structure

```text
NEXORA/
â”‚
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ public/
â”‚   â””â”€â”€ package.json
â”‚
â”œâ”€â”€ resume-service/
â”‚   â”œâ”€â”€ app/
â”‚   â”‚   â”œâ”€â”€ main.py
â”‚   â”‚   â”œâ”€â”€ routes/
â”‚   â”‚   â”œâ”€â”€ schemas/
â”‚   â”‚   â””â”€â”€ services/
â”‚   â”‚
â”‚   â”œâ”€â”€ storage/
â”‚   â”œâ”€â”€ tests/
â”‚   â””â”€â”€ requirements.txt
â”‚
â””â”€â”€ README.md
```

## 5. Installation and Setup

### Prerequisites
- Python 3.12 or compatible version
- Node.js and npm
- Git

### Backend Setup

Navigate to the backend directory:

```powershell
cd resume-service
```

Activate the existing virtual environment from the project root:

```powershell
..\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
```

## 6. Running the Application

### Start Backend

From the `resume-service` directory:

```powershell
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

Backend URL:

http://127.0.0.1:8001

Swagger documentation:

http://127.0.0.1:8001/docs

### Start Frontend

From the `frontend` directory:

```powershell
npm run dev
```

Frontend URL:

http://localhost:5173/

## 7. API Endpoints

Base API prefix:

`/api/v1/resumes`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload` | Upload and process a resume |
| GET | `/{resume_id}/download` | Download a resume |
| GET | `/candidates` | List candidates |
| GET | `/candidates/{candidate_id}` | Retrieve candidate details |
| DELETE | `/candidates/{candidate_id}` | Delete a candidate |
| GET | `/search` | Search candidates |
| GET | `/search/skills` | Search candidates by skills |

Complete API documentation is available through Swagger.

## 8. Database

NEXORA uses SQLite to store candidate information.

Database location:

```text
resume-service/storage/candidate_index.db
```

The candidate index stores information such as:
- Candidate name and contact details
- Skills
- Location
- Work experience
- Education
- Internship information

## 9. Testing

The backend uses Pytest for automated testing.

Run tests from the `resume-service` directory:

```powershell
..\.venv\Scripts\python.exe -m pytest -v
```

**Latest verified result: 63 tests passed.**

## 10. Supported File Formats

| Format | Support |
|---|---|
| PDF | Supported |
| DOCX | Supported |
| Maximum file size | 10 MB |

## 11. Project Status

The main application features have been implemented and tested:

- Resume upload and validation
- PDF and DOCX text extraction
- Resume parsing
- Duplicate detection
- Candidate indexing
- Candidate retrieval
- Skill-based candidate search
- Resume download and deletion
- React frontend integration
- Automated backend testing

**Latest verified backend test result: 63 passed.**

---

**Project Name:** NEXORA
**Project Type:** Resume Parsing Web Application
**Frontend:** React + TypeScript
**Backend:** Python + FastAPI
**Database:** SQLite
