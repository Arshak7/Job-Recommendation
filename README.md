# Job Recommendation AI System

A simple, AI-powered job recommendation system that analyzes resumes and matches candidates with jobs from a local dataset.

## 🚀 Features

- **Resume Analysis**: Upload PDF resume and get AI-powered skill extraction
- **Smart Job Matching**: Match your skills against 40+ job listings
- **Match Scoring**: See how well your skills match each job (%)
- **Filtering**: Filter by location, job type, and match score
- **Export**: Download matched jobs as CSV
- **No Scraping**: Uses local dataset - no API rate limits!

## 🛠️ Technology Stack

- **AI Model**: Groq Kimi K2 (moonshotai/kimi-k2-instruct-0905)
- **Frontend**: Streamlit
- **Data**: Local CSV dataset (40+ jobs)

## 📋 Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy template
cp .env.example .env

# Edit .env and add your Groq API key
# Get free key at: https://console.groq.com
```

### 3. Run the App

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## 📁 Project Structure

```
job-recommendation/
├── app.py              # Streamlit Web UI
├── resume.py           # Resume analysis & job matching
├── jobs_dataset.csv    # Job listings database
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
└── README.md           # This file
```

## 📊 Job Dataset

The `jobs_dataset.csv` contains 40+ job listings with:
- Job Title, Company Name, Location
- Salary Range, Job Type
- Experience Required
- Skills Required
- Job Description

You can add more jobs by editing the CSV file.

## 🔧 How It Works

1. **Upload Resume**: PDF text is extracted using PyPDF2
2. **AI Analysis**: Groq Kimi K2 extracts skills and recommends roles
3. **Skill Matching**: Your skills are matched against job requirements
4. **Scoring**: Each job gets a match score based on skill overlap
5. **Results**: Jobs are sorted by match score and displayed

## 📝 Adding More Jobs

Edit `jobs_dataset.csv` and add rows with these columns:
- Job Title
- Company Name
- Location
- Salary
- Job Type
- Experience Required
- Skills Required (comma-separated)
- Job Description

## 🐛 Troubleshooting

**"No skills detected"**: Ensure PDF is text-based, not scanned.

**API Error**: Check your GROQ_API_KEY in .env file.

**No matches**: Add more jobs to the dataset or check skill spelling.

## 📄 License

MIT License
