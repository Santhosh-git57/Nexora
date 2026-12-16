# NEXORA Resume Processing Service

**Python + FastAPI**

## 1. Project Overview

The NEXORA Resume Processing Service is a Python-based microservice developed for Hire Hubb.

It processes candidate resumes, extracts information, identifies duplicate resumes, stores candidate details, and provides APIs for candidate search and retrieval.

The service supports PDF and DOCX resume formats.

## 2. Technology Stack

- **Programming Language:** Python 3.12
- **Framework:** FastAPI
- **API Server:** Uvicorn
- **Database:** SQLite
- **Data Validation:** Pydantic
- **PDF Processing:** PyMuPDF
- **DOCX Processing:** python-docx
- **Testing:** Pytest

## 3. Main Features

### Resume Upload
- Accepts PDF and DOCX files.
- Validates file format and content.
- Enforces a maximum upload size of 10 MB.
- Generates a unique ID for each uploaded resume.
- Stores uploaded files in the resume storage directory.

### Resume Text Extraction
- Extracts text from PDF documents.
- Extracts text from DOCX documents.

### Resume Parsing
Extracts structured candidate information, including:

- Personal information
- Email and phone number
- Location
- Technical and professional skills
- Work experience
- Education
- Projects
- Certifications
- Internships
- Additional resume sections

Missing information is handled without requiring every field to be present.

### Duplicate Detection
The service identifies:
- Exact duplicate files using SHA-256 hashing.
- Existing candidates using available identity information, such as email or phone number and name.
- Candidates with matching name and location when email and phone information are unavailable in the existing record.

Duplicate uploads are rejected with an appropriate HTTP error response.

### Candidate Indexing
- Stores extracted candidate information in SQLite.
- Maintains a searchable candidate index.
- Refreshes existing candidate records when resumes are reindexed.
- Normalizes resume paths to prevent duplicate database entries.

### Candidate Search
Supports candidate searches using:
- Keywords
- Skills
- Multiple skill keywords
- Candidate information indexed from resumes

## 4. Project Structure

```text
resume-service/
│
├── app/
│   ├── main.py
│   │
│   ├── routes/
│   │   └── resume.py
│   │
│   ├── schemas/
│   │   └── resume.py
│   │
│   └── services/
│       ├── candidate_index.py
│       ├── data_cleaner.py
│       ├── duplicate_detector.py
│       ├── resume_parser.py
│       └── text_extraction.py
│
├── storage/
│   ├── resumes/
│   └── candidate_index.db
│
├── tests/
│
├── requirements.txt
└── README.md
```

*Note: This structure describes the main service components. Additional files may exist in the project.*

## 5. Installation and Setup

### Prerequisites

- Python 3.12 or compatible version
- pip
- Git (if cloning the repository)

### Step 1: Navigate to the service directory

```powershell
cd resume-service
```

### Step 2: Activate the virtual environment

If the project virtual environment is located in the parent directory:

```powershell
..\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## 6. Running the Application

Start the FastAPI application using:

```powershell
python -m uvicorn app.main:app --reload
```

The application will be available at:

**Base URL:** http://127.0.0.1:8000

**Swagger API Documentation:** http://127.0.0.1:8000/docs

**Alternative API Documentation:** http://127.0.0.1:8000/redoc

## 7. API Endpoints

All resume API routes use the prefix:

`/api/v1/resumes`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload` | Upload and process a resume |
| GET | `/{resume_id}/download` | Download a stored resume |
| GET | `/candidates` | Retrieve candidate records |
| GET | `/candidates/{candidate_id}` | Retrieve a candidate by ID |
| DELETE | `/candidates/{candidate_id}` | Delete a candidate and associated resume |
| GET | `/search?keyword=...` | Search candidates by keyword |
| GET | `/search/skills?skills=...` | Search candidates by skills |

For complete request parameters, response schemas, and interactive testing, use the Swagger documentation at `/docs`.

## 8. Database

The service uses SQLite to store candidate information.

**Database location:**

```text
storage/candidate_index.db
```

The candidate index stores information such as:

- Candidate name
- Email
- Normalized phone number
- Skills
- Location
- Professional headline
- Work experience
- Job titles and companies
- Education details
- Internship information

The database is initialized by the application, and candidate indexing is performed through the candidate indexing service.

## 9. Running Tests

The project uses Pytest for automated testing.

Run the complete test suite:

```powershell
python -m pytest -v
```

The current test suite contains **63 passing tests**.

## 10. Resume Storage

Uploaded resumes are stored in:

```text
storage/resumes/
```

Each uploaded resume receives a unique UUID-based filename.

Supported formats:

- `.pdf`
- `.docx`

Maximum upload size: **10 MB**

## 11. Error Handling

The service uses appropriate HTTP status codes for common errors.

| Status Code | Description |
|---|---|
| 200 | Request successful |
| 400 | Invalid request or file |
| 404 | Candidate or resume not found |
| 409 | Duplicate resume or candidate |
| 413 | Uploaded file exceeds size limit |

## 12. Current Project Status

The following components have been implemented and tested:

- Resume upload and validation
- PDF and DOCX text extraction
- Structured resume parsing
- Duplicate file detection
- Candidate duplicate detection
- SQLite candidate indexing
- Candidate search
- Candidate retrieval and deletion
- Resume download
- Automated test suite

**Latest test result: 63 tests passing.**

---

**Project:** NEXORA Resume Processing Service  
**Organization:** Hire Hubb  
**Framework:** Python + FastAPI