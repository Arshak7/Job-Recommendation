"""
Advanced Job Matching Engine
Provides smart skill matching with synonyms, weighted scoring, and career insights.
"""

import json
import os
from typing import List, Dict, Tuple
import pandas as pd

# Load skills mapping
def load_skills_mapping():
    """Load skills mapping from JSON file."""
    mapping_path = os.path.join(os.path.dirname(__file__), 'skills_mapping.json')
    if os.path.exists(mapping_path):
        with open(mapping_path, 'r') as f:
            return json.load(f)
    return {}

SKILLS_MAPPING = load_skills_mapping()


def normalize_skill(skill: str) -> str:
    """Normalize a skill name to lowercase and stripped."""
    return skill.lower().strip()


def expand_skill_with_synonyms(skill: str) -> List[str]:
    """
    Expand a skill to include all its synonyms.
    Returns list of all possible names for this skill.
    """
    skill_lower = normalize_skill(skill)
    synonyms = SKILLS_MAPPING.get('skill_synonyms', {})
    
    expanded = [skill_lower]
    
    # Check if skill is a main skill with synonyms
    if skill_lower in synonyms:
        expanded.extend(synonyms[skill_lower])
    
    # Check if skill is a synonym of another skill
    for main_skill, syn_list in synonyms.items():
        if skill_lower in [normalize_skill(s) for s in syn_list]:
            expanded.append(main_skill)
            expanded.extend(syn_list)
    
    return list(set(expanded))


def get_skill_category(skill: str) -> str:
    """Get the category of a skill."""
    skill_lower = normalize_skill(skill)
    categories = SKILLS_MAPPING.get('skill_categories', {})
    
    for category, skills in categories.items():
        if skill_lower in [normalize_skill(s) for s in skills]:
            return category
    
    return 'other'


def calculate_match_score(user_skills: List[str], job_skills: List[str]) -> Tuple[float, List[str], List[str]]:
    """
    Calculate match score between user skills and job requirements.
    Uses synonym matching for better accuracy.
    
    Returns: (score, matching_skills, missing_skills)
    """
    if not job_skills:
        return 0, [], []
    
    # Expand user skills with synonyms
    user_skills_expanded = set()
    for skill in user_skills:
        user_skills_expanded.update(expand_skill_with_synonyms(skill))
    
    # Check each job skill
    matching = []
    missing = []
    
    for job_skill in job_skills:
        job_skill_expanded = set(expand_skill_with_synonyms(job_skill))
        
        # Check if any expanded form matches
        if user_skills_expanded & job_skill_expanded:
            matching.append(job_skill)
        else:
            missing.append(job_skill)
    
    # Calculate weighted score
    # Give more weight to primary skills (first few in the list)
    total_weight = 0
    matched_weight = 0
    
    for i, skill in enumerate(job_skills):
        weight = 1.0 if i >= 3 else 1.5  # First 3 skills have higher weight
        total_weight += weight
        if skill in matching:
            matched_weight += weight
    
    score = (matched_weight / total_weight * 100) if total_weight > 0 else 0
    
    return round(score, 1), matching, missing


def match_jobs_advanced(user_skills: List[str], user_experience: str, job_df: pd.DataFrame) -> List[Dict]:
    """
    Advanced job matching with smart scoring.
    
    Returns list of matched jobs sorted by relevance.
    """
    matched_jobs = []
    
    for _, job in job_df.iterrows():
        # Parse job skills
        job_skills_str = str(job.get('Skills Required', ''))
        job_skills = [s.strip() for s in job_skills_str.split(',') if s.strip()]
        
        # Calculate match score
        score, matching, missing = calculate_match_score(user_skills, job_skills)
        
        if score > 0:  # Include jobs with any match
            # Experience level bonus/penalty
            exp_match = check_experience_match(user_experience, job.get('Experience Years', ''))
            if exp_match:
                score = min(100, score + 5)  # Small bonus for experience match
            
            matched_jobs.append({
                'Job ID': job.get('Job ID', ''),
                'Job Title': job.get('Job Title', ''),
                'Company Name': job.get('Company Name', ''),
                'Location': job.get('Location', ''),
                'Salary Min': job.get('Salary Min', 0),
                'Salary Max': job.get('Salary Max', 0),
                'Salary Range': f"₹{job.get('Salary Min', 0):,} - ₹{job.get('Salary Max', 0):,}",
                'Job Type': job.get('Job Type', ''),
                'Experience Level': job.get('Experience Level', ''),
                'Experience Years': job.get('Experience Years', ''),
                'Skills Required': job_skills_str,
                'Education Required': job.get('Education Required', ''),
                'Job Description': job.get('Job Description', ''),
                'Responsibilities': job.get('Responsibilities', ''),
                'Benefits': job.get('Benefits', ''),
                'Apply URL': job.get('Apply URL', ''),
                'Company Website': job.get('Company Website', ''),
                'Industry': job.get('Industry', ''),
                'Posted Date': job.get('Posted Date', ''),
                'Match Score': score,
                'Matching Skills': matching,
                'Missing Skills': missing,
                'Experience Match': exp_match
            })
    
    # Sort by match score
    matched_jobs.sort(key=lambda x: x['Match Score'], reverse=True)
    
    return matched_jobs


def check_experience_match(user_exp: str, job_exp: str) -> bool:
    """Check if user experience matches job requirements."""
    if not user_exp or not job_exp:
        return True  # Can't determine, assume match
    
    user_exp_lower = user_exp.lower()
    job_exp_lower = job_exp.lower()
    
    # Extract years from strings
    user_years = 0
    if '0-1' in user_exp_lower or 'fresher' in user_exp_lower:
        user_years = 0
    elif '1-2' in user_exp_lower:
        user_years = 1
    elif '2-3' in user_exp_lower or '2-4' in user_exp_lower:
        user_years = 2
    elif '3-5' in user_exp_lower:
        user_years = 4
    elif '5+' in user_exp_lower or '5-8' in user_exp_lower:
        user_years = 6
    
    # Check if user meets minimum
    if '0-1' in job_exp_lower or '0-2' in job_exp_lower:
        return user_years <= 3
    elif '1-3' in job_exp_lower or '2-4' in job_exp_lower:
        return user_years >= 1 and user_years <= 5
    elif '3-5' in job_exp_lower or '3-6' in job_exp_lower:
        return user_years >= 2
    elif '5+' in job_exp_lower or '5-8' in job_exp_lower or '6-10' in job_exp_lower:
        return user_years >= 4
    
    return True


def get_career_path(current_role: str) -> Dict:
    """Get career path suggestions for a role."""
    career_paths = SKILLS_MAPPING.get('career_paths', {})
    
    role_key = current_role.lower().replace(' ', '_')
    
    # Find matching career path
    for key, path in career_paths.items():
        if key in role_key or role_key in key:
            return path
    
    # Default path
    return {
        'next_roles': ['Senior ' + current_role, 'Lead ' + current_role, 'Manager'],
        'skills_to_learn': ['Leadership', 'System Design', 'Communication']
    }


def get_learning_resources(skills: List[str]) -> Dict[str, List[Dict]]:
    """Get learning resources for skills."""
    resources = SKILLS_MAPPING.get('learning_resources', {})
    
    result = {}
    for skill in skills:
        skill_lower = normalize_skill(skill)
        if skill_lower in resources:
            result[skill] = resources[skill_lower]
    
    return result


def get_salary_insights(matched_jobs: List[Dict], user_experience: str) -> Dict:
    """Calculate salary insights from matched jobs."""
    if not matched_jobs:
        return {}
    
    # Get top matches (score > 50)
    top_matches = [j for j in matched_jobs if j['Match Score'] >= 50]
    if not top_matches:
        top_matches = matched_jobs[:10]
    
    salaries_min = [j['Salary Min'] for j in top_matches if j['Salary Min']]
    salaries_max = [j['Salary Max'] for j in top_matches if j['Salary Max']]
    
    if not salaries_min or not salaries_max:
        return {}
    
    return {
        'expected_min': int(sum(salaries_min) / len(salaries_min)),
        'expected_max': int(sum(salaries_max) / len(salaries_max)),
        'market_min': min(salaries_min),
        'market_max': max(salaries_max),
        'sample_size': len(top_matches)
    }


def get_skills_gap_analysis(user_skills: List[str], target_role: str, job_df: pd.DataFrame) -> Dict:
    """
    Analyze skills gap between user skills and target role requirements.
    """
    # Find jobs matching target role
    target_jobs = job_df[job_df['Job Title'].str.lower().str.contains(target_role.lower(), na=False)]
    
    if target_jobs.empty:
        return {'missing_skills': [], 'common_requirements': []}
    
    # Collect all required skills
    all_skills = []
    for skills in target_jobs['Skills Required']:
        all_skills.extend([s.strip() for s in str(skills).split(',')])
    
    # Count skill frequency
    from collections import Counter
    skill_freq = Counter([s.lower() for s in all_skills])
    common_skills = [s for s, _ in skill_freq.most_common(10)]
    
    # Find missing skills
    user_skills_lower = [s.lower() for s in user_skills]
    user_skills_expanded = set()
    for skill in user_skills:
        user_skills_expanded.update(expand_skill_with_synonyms(skill))
    
    missing = []
    for skill in common_skills:
        skill_expanded = set(expand_skill_with_synonyms(skill))
        if not (user_skills_expanded & skill_expanded):
            missing.append(skill.title())
    
    return {
        'missing_skills': missing[:5],  # Top 5 missing skills
        'common_requirements': [s.title() for s in common_skills]
    }
