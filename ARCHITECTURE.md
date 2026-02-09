# Job Recommendation System - Architecture & Workflow

## Project Overview

A streamlined AI-powered Job Recommendation System that analyzes resumes and matches candidates with jobs from a local CSV dataset. No web scraping required.

## Technology Stack

- **AI Model**: Groq Kimi K2 (moonshotai/kimi-k2-instruct-0905)
- **Frontend**: Streamlit
- **Data Storage**: CSV file (jobs_dataset.csv)
- **PDF Processing**: PyPDF2

---

## System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UI[Streamlit Web App<br/>app.py]
    end
    
    subgraph "Core Processing"
        RESUME[Resume Analyzer<br/>resume.py]
        MATCHER[Job Matcher<br/>resume.py]
    end
    
    subgraph "AI Service"
        GROQ[Groq Kimi K2 API]
    end
    
    subgraph "Data"
        DATASET[jobs_dataset.csv<br/>40+ Job Listings]
    end
    
    UI -->|PDF Upload| RESUME
    RESUME -->|Extract Skills| GROQ
    GROQ -->|Skills + Roles| RESUME
    RESUME -->|User Skills| MATCHER
    MATCHER -->|Load Jobs| DATASET
    MATCHER -->|Matched Jobs| UI
```

---

## File Structure

```
job-recommendation/
├── app.py              # Streamlit Web UI (main entry point)
├── resume.py           # AI analysis & job matching logic
├── jobs_dataset.csv    # Job listings database
├── requirements.txt    # Python dependencies
├── .env                # API keys (not in git)
├── .env.example        # Environment template
└── README.md           # Documentation
```

---

## Component Details

### 1. app.py - Streamlit Web Interface

**Purpose**: User-facing web application

**Features**:
- PDF resume upload
- Real-time skill analysis display
- Job matching with filters
- CSV export of results

**Workflow Steps**:
1. Upload Resume (PDF)
2. Analyze with AI
3. Display extracted skills
4. Match against job database
5. Filter and download results

---

### 2. resume.py - Core Logic

**Functions**:

| Function | Purpose |
|----------|---------|
| `extract_skills_and_roles()` | Call Groq API to analyze resume |
| `get_job_recommendations()` | Legacy wrapper for compatibility |
| `match_jobs_from_dataset()` | Match skills against job CSV |

**Token Optimization**:
- Resumes truncated to 3000 chars
- Concise JSON prompts
- max_tokens: 1500

---

### 3. jobs_dataset.csv - Job Database

**Columns**:
- Job Title
- Company Name
- Location
- Salary
- Job Type
- Experience Required
- Skills Required (comma-separated)
- Job Description

**Current Data**: 40+ job listings across:
- Tech companies (TCS, Infosys, Wipro, Google, Amazon, etc.)
- Various roles (Developer, Data Scientist, DevOps, etc.)
- Multiple locations (Bangalore, Hyderabad, Mumbai, etc.)

---

## Complete Workflow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit App
    participant Resume as resume.py
    participant Groq as Groq API
    participant CSV as jobs_dataset.csv

    User->>UI: Upload PDF Resume
    UI->>Resume: Extract text from PDF
    Resume->>Groq: Send resume (truncated)
    Groq-->>Resume: Return skills + roles (JSON)
    Resume-->>UI: Display analysis results
    
    UI->>Resume: Request job matching
    Resume->>CSV: Load job dataset
    Resume->>Resume: Calculate match scores
    Resume-->>UI: Return sorted matches
    UI->>User: Display matched jobs
    
    User->>UI: Apply filters
    UI->>User: Show filtered results
    User->>UI: Download CSV
```

---

## Matching Algorithm

### Skill Matching Process

1. **Normalize Skills**: Convert to lowercase, trim whitespace
2. **Extract Job Skills**: Parse comma-separated skills from CSV
3. **Calculate Overlap**: Find intersection of user skills and job skills
4. **Score Calculation**: 
   ```
   Match Score = (Matching Skills / Total Required Skills) × 100
   ```
5. **Sort & Filter**: Return jobs sorted by score, apply user filters

---

## API Usage

### Groq Kimi K2 Configuration

```python
model = "moonshotai/kimi-k2-instruct-0905"
temperature = 0.3  # Low for consistency
max_tokens = 1500  # Stay within limits
```

### Prompt Structure

```json
{
    "technical_skills": ["skill1", "skill2"],
    "soft_skills": ["skill1", "skill2"],
    "experience_years": "0-2",
    "education": "Bachelor's/Master's/PhD",
    "recommended_roles": ["role1", "role2"],
    "skill_suggestions": [...]
}
```

---

## Environment Configuration

### Required Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Groq API key for Kimi K2 |

### Setup

```bash
cp .env.example .env
# Edit .env and add GROQ_API_KEY
```

---

## Running the Application

```bash
# Activate virtual environment
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

Access at: http://localhost:8501

---

## Extending the Dataset

### Adding New Jobs

Edit `jobs_dataset.csv`:

```csv
Job Title,Company Name,Location,Salary,Job Type,Experience Required,Skills Required,Job Description
New Role,Company,City,500000-800000,Full-time,1-3 years,"Skill1, Skill2, Skill3","Description here"
```

### Best Practices

- Use consistent skill naming
- Include both technical and common skills
- Keep descriptions concise

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| No skills detected | Scanned PDF | Use text-based PDF |
| API rate limit | Too many requests | Wait and retry |
| No job matches | Skills mismatch | Check skill spellings in CSV |

---

## Performance Notes

- Resume analysis: ~2-3 seconds
- Job matching: Instant (local)
- Token usage: ~500-1500 per request

---

## Future Enhancements

1. **More Jobs**: Expand dataset to 500+ listings
2. **Skill Synonyms**: Map similar skills (e.g., "JS" → "JavaScript")
3. **Experience Matching**: Factor in years of experience
4. **Save Profiles**: Store user analyses for later
5. **Job Alerts**: Notify when new matching jobs added
