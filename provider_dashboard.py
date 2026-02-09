"""
Job Provider Dashboard for Jobsoo Portal
Allows job providers to post, view, edit, and delete job listings
"""

import streamlit as st
import pandas as pd
import os
from datetime import datetime
import uuid
from email_service import send_job_posted_notification

# Job dataset path
JOBS_FILE = os.path.join(os.path.dirname(__file__), 'jobs_dataset.csv')


def load_jobs():
    """Load jobs from CSV."""
    if os.path.exists(JOBS_FILE):
        return pd.read_csv(JOBS_FILE)
    return pd.DataFrame()


def save_jobs(df):
    """Save jobs to CSV."""
    df.to_csv(JOBS_FILE, index=False)


def generate_job_id():
    """Generate unique job ID."""
    return f"JOB{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:4].upper()}"


def add_job(job_data: dict, provider_email: str):
    """Add a new job to the dataset."""
    df = load_jobs()
    
    # Add metadata
    job_data['Job ID'] = generate_job_id()
    job_data['Posted Date'] = datetime.now().strftime('%Y-%m-%d')
    job_data['Posted By'] = provider_email
    
    # Add to dataframe
    new_row = pd.DataFrame([job_data])
    df = pd.concat([df, new_row], ignore_index=True)
    
    save_jobs(df)
    return job_data['Job ID']


def get_provider_jobs(provider_email: str):
    """Get jobs posted by a specific provider."""
    df = load_jobs()
    if 'Posted By' in df.columns:
        return df[df['Posted By'] == provider_email]
    return pd.DataFrame()


def delete_job(job_id: str):
    """Delete a job by ID."""
    df = load_jobs()
    df = df[df['Job ID'] != job_id]
    save_jobs(df)


def render_provider_dashboard(user):
    """Render the job provider dashboard."""
    
    st.markdown("""
    <style>
        .provider-header {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            padding: 30px;
            border-radius: 16px;
            color: white;
            margin-bottom: 30px;
        }
        .stat-card {
            background: linear-gradient(145deg, #1a1a2e 0%, #16213e 100%);
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            border: 1px solid #2a2a4a;
        }
        .stat-number {
            font-size: 2.5rem;
            font-weight: 700;
            color: #38ef7d;
        }
        .form-section {
            background: linear-gradient(145deg, #1a1a2e 0%, #16213e 100%);
            padding: 30px;
            border-radius: 16px;
            border: 1px solid #2a2a4a;
            margin: 20px 0;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown(f"""
    <div class="provider-header">
        <h1>📝 Job Provider Dashboard</h1>
        <p>Welcome, {user['name']}! Post and manage your job listings.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats
    my_jobs = get_provider_jobs(user['email'])
    total_jobs = len(load_jobs())
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(my_jobs)}</div>
            <p>Your Jobs</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{total_jobs}</div>
            <p>Total Jobs on Platform</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{user.get('login_count', 1)}</div>
            <p>Your Logins</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # Tabs
    tab1, tab2 = st.tabs(["📝 Post New Job", "📋 My Posted Jobs"])
    
    with tab1:
        render_job_form(user)
    
    with tab2:
        render_my_jobs(user)


def render_job_form(user):
    """Render the job posting form."""
    
    st.markdown("### ✨ Post a New Job")
    st.markdown("Fill in the details below to post your job listing.")
    
    with st.form("job_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            job_title = st.text_input("Job Title *", placeholder="e.g., Senior Python Developer")
            company_name = st.text_input("Company Name *", placeholder="e.g., Tech Corp")
            
            locations = ["Bangalore", "Hyderabad", "Mumbai", "Chennai", "Pune", "Delhi", "Gurgaon", "Noida", "Kolkata", "Remote", "Multiple"]
            location = st.selectbox("Location *", locations)
            
            industries = ["IT Services", "Technology", "E-commerce", "Fintech", "Healthcare", "Banking", "Finance", "Consulting", "SaaS", "AI", "Gaming", "Entertainment", "Retail", "FMCG", "Pharmaceutical", "Robotics", "Other"]
            industry = st.selectbox("Industry *", industries)
            
            job_types = ["Full-time", "Part-time", "Contract", "Internship", "Freelance"]
            job_type = st.selectbox("Job Type *", job_types)
            
            exp_levels = ["Entry", "Mid", "Senior", "Lead", "Manager"]
            experience_level = st.selectbox("Experience Level *", exp_levels)
            
            exp_years = ["0-1 years", "0-2 years", "1-3 years", "2-4 years", "3-5 years", "4-6 years", "5-8 years", "6-10 years", "10+ years"]
            experience_years = st.selectbox("Experience Required *", exp_years)
        
        with col2:
            salary_min = st.number_input("Minimum Salary (₹/year) *", min_value=100000, max_value=10000000, value=500000, step=50000)
            salary_max = st.number_input("Maximum Salary (₹/year) *", min_value=100000, max_value=10000000, value=1000000, step=50000)
            
            education_options = ["Bachelor's", "Master's", "PhD", "Bachelor's (Pursuing)", "Any Graduate", "Not Required"]
            education_required = st.selectbox("Education Required *", education_options)
            
            skills_required = st.text_area("Skills Required * (comma-separated)", placeholder="e.g., Python, SQL, Machine Learning, Communication")
            
            apply_url = st.text_input("Apply URL *", placeholder="https://yourcompany.com/careers/job-id")
            company_website = st.text_input("Company Website", placeholder="https://yourcompany.com")
        
        st.markdown("#### 📝 Job Details")
        
        job_description = st.text_area("Job Description *", placeholder="Describe the role, team, and what the candidate will work on...", height=100)
        responsibilities = st.text_area("Key Responsibilities *", placeholder="List the main responsibilities and duties...", height=100)
        benefits = st.text_area("Benefits & Perks", placeholder="e.g., Health insurance, Stock options, Remote work, Flexible hours...", height=80)
        
        st.divider()
        
        submitted = st.form_submit_button("🚀 Post Job", type="primary", use_container_width=True)
        
        if submitted:
            # Validation
            if not all([job_title, company_name, skills_required, job_description, responsibilities, apply_url]):
                st.error("Please fill in all required fields marked with *")
            elif salary_min > salary_max:
                st.error("Minimum salary cannot be greater than maximum salary")
            else:
                # Create job data
                job_data = {
                    "Job Title": job_title,
                    "Company Name": company_name,
                    "Location": location,
                    "Salary Min": salary_min,
                    "Salary Max": salary_max,
                    "Job Type": job_type,
                    "Experience Level": experience_level,
                    "Experience Years": experience_years,
                    "Skills Required": skills_required,
                    "Education Required": education_required,
                    "Job Description": job_description,
                    "Responsibilities": responsibilities,
                    "Benefits": benefits,
                    "Apply URL": apply_url,
                    "Company Website": company_website,
                    "Industry": industry
                }
                
                # Add job
                job_id = add_job(job_data, user['email'])
                
                # Send notification email
                send_job_posted_notification(user['email'], job_title, company_name)
                
                st.success(f"✅ Job posted successfully! Job ID: {job_id}")
                st.balloons()


def render_my_jobs(user):
    """Render the list of jobs posted by the provider."""
    
    st.markdown("### 📋 Your Posted Jobs")
    
    my_jobs = get_provider_jobs(user['email'])
    
    if my_jobs.empty:
        st.info("You haven't posted any jobs yet. Go to 'Post New Job' tab to create your first listing!")
        return
    
    st.markdown(f"**Total: {len(my_jobs)} jobs**")
    
    for idx, job in my_jobs.iterrows():
        with st.expander(f"🏢 {job['Job Title']} at {job['Company Name']}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Location:** {job['Location']}")
                st.write(f"**Salary:** ₹{job.get('Salary Min', 'N/A'):,} - ₹{job.get('Salary Max', 'N/A'):,}")
                st.write(f"**Experience:** {job['Experience Years']}")
                st.write(f"**Industry:** {job.get('Industry', 'N/A')}")
            
            with col2:
                st.write(f"**Job Type:** {job['Job Type']}")
                st.write(f"**Posted:** {job.get('Posted Date', 'N/A')}")
                st.write(f"**Job ID:** {job['Job ID']}")
            
            st.write(f"**Skills:** {job['Skills Required']}")
            st.write(f"**Description:** {job['Job Description']}")
            
            # Delete button
            if st.button(f"🗑️ Delete Job", key=f"delete_{job['Job ID']}"):
                delete_job(job['Job ID'])
                st.success("Job deleted!")
                st.rerun()
