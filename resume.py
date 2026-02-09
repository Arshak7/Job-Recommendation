import os
import json
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)
GROQ_MODEL = "moonshotai/kimi-k2-instruct-0905"

def extract_skills_and_roles(resume_text):
    """
    Extract skills and recommend job roles from resume using Groq API.
    Optimized for token limits by keeping prompts concise.
    """
    # Truncate resume if too long (keep first 3000 chars to stay within limits)
    resume_truncated = resume_text[:3000] if len(resume_text) > 3000 else resume_text
    
    prompt = f"""Analyze this resume and extract:
1. List of technical skills (programming languages, tools, frameworks)
2. List of soft skills
3. Years of experience (approximate)
4. Education level
5. Top 5 recommended job roles

Resume:
{resume_truncated}

Respond in JSON format only:
{{
    "technical_skills": ["skill1", "skill2"],
    "soft_skills": ["skill1", "skill2"],
    "experience_years": "0-2",
    "education": "Bachelor's/Master's/PhD",
    "recommended_roles": ["role1", "role2", "role3", "role4", "role5"],
    "skill_suggestions": [
        {{"skill": "Skill Name", "reason": "Why to learn", "resources": ["url1", "url2"]}}
    ]
}}"""
    
    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a career advisor. Respond only with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1500
        )
        
        response = completion.choices[0].message.content
        
        # Clean response - extract JSON
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            data = json.loads(json_match.group())
            return data
        else:
            return None
            
    except Exception as e:
        print(f"Error in API call: {e}")
        return None


def get_job_recommendations(resume_text):
    """
    Legacy function for compatibility - calls extract_skills_and_roles.
    """
    result = extract_skills_and_roles(resume_text)
    
    if result:
        # Format for backward compatibility
        skill_suggestions = []
        for suggestion in result.get("skill_suggestions", []):
            skill_suggestions.append({
                "Skill": suggestion.get("skill", ""),
                "Websites": suggestion.get("resources", [])
            })
        
        return {
            "Recommended Job Roles": result.get("recommended_roles", []),
            "Skill Suggestions": skill_suggestions,
            "Technical Skills": result.get("technical_skills", []),
            "Soft Skills": result.get("soft_skills", []),
            "Experience": result.get("experience_years", "Unknown"),
            "Education": result.get("education", "Unknown")
        }
    else:
        return {
            "Recommended Job Roles": [],
            "Skill Suggestions": [],
            "Technical Skills": [],
            "Soft Skills": [],
            "Experience": "Unknown",
            "Education": "Unknown"
        }


def match_jobs_from_dataset(user_skills, job_df):
    """
    Match jobs from dataset based on user skills.
    Returns matched jobs sorted by relevance score.
    """
    matched_jobs = []
    
    # Normalize user skills to lowercase
    user_skills_lower = [skill.lower().strip() for skill in user_skills]
    
    for _, job in job_df.iterrows():
        # Get required skills for this job
        job_skills = [s.strip().lower() for s in str(job.get('Skills Required', '')).split(',')]
        
        # Calculate match score
        matching_skills = set(user_skills_lower) & set(job_skills)
        total_required = len(job_skills)
        
        if total_required > 0:
            match_score = len(matching_skills) / total_required * 100
        else:
            match_score = 0
        
        if match_score > 0:  # Only include jobs with some match
            matched_jobs.append({
                'Job Title': job.get('Job Title', ''),
                'Company Name': job.get('Company Name', ''),
                'Location': job.get('Location', ''),
                'Salary': job.get('Salary', ''),
                'Job Type': job.get('Job Type', ''),
                'Experience Required': job.get('Experience Required', ''),
                'Skills Required': job.get('Skills Required', ''),
                'Job Description': job.get('Job Description', ''),
                'Match Score': round(match_score, 1),
                'Matching Skills': list(matching_skills)
            })
    
    # Sort by match score (highest first)
    matched_jobs.sort(key=lambda x: x['Match Score'], reverse=True)
    
    return matched_jobs
