"""
Job Seeker Dashboard for Jobsoo Portal
AI-powered resume analysis and job matching
"""

import streamlit as st
from PyPDF2 import PdfReader
import pandas as pd
import os
from resume import extract_skills_and_roles
from job_matcher import (
    match_jobs_advanced, 
    get_career_path, 
    get_learning_resources,
    get_salary_insights
)

# Job dataset path
JOBS_FILE = os.path.join(os.path.dirname(__file__), 'jobs_dataset.csv')


def load_jobs():
    """Load jobs from CSV."""
    if os.path.exists(JOBS_FILE):
        return pd.read_csv(JOBS_FILE)
    return pd.DataFrame()


def render_seeker_dashboard(user):
    """Render the job seeker dashboard."""
    
    st.markdown("""
    <style>
        .seeker-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 30px;
            border-radius: 16px;
            color: white;
            margin-bottom: 30px;
        }
        .skill-tag {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #FFFFFF !important;
            padding: 8px 16px;
            border-radius: 25px;
            margin: 4px;
            display: inline-block;
            font-size: 0.85rem;
            font-weight: 500;
        }
        .skill-tag-match {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: #FFFFFF !important;
            padding: 6px 12px;
            border-radius: 20px;
            margin: 3px;
            display: inline-block;
            font-size: 0.8rem;
        }
        .skill-tag-missing {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: #FFFFFF !important;
            padding: 6px 12px;
            border-radius: 20px;
            margin: 3px;
            display: inline-block;
            font-size: 0.8rem;
        }
        .job-card {
            background: linear-gradient(145deg, #1a1a2e 0%, #16213e 100%);
            border: 1px solid #2a2a4a;
            padding: 24px;
            border-radius: 16px;
            margin-bottom: 20px;
        }
        .job-card h3 {
            color: #667eea !important;
            font-size: 1.3rem;
            margin-bottom: 12px;
        }
        .job-card p {
            color: #b8b8d1 !important;
            margin: 6px 0;
        }
        .match-score {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            color: #FFFFFF !important;
            padding: 10px 20px;
            border-radius: 25px;
            font-size: 1.2rem;
            font-weight: 700;
        }
        .match-score-low {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        .match-score-med {
            background: linear-gradient(135deg, #f7971e 0%, #ffd200 100%);
        }
        .apply-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white !important;
            padding: 12px 24px;
            border-radius: 25px;
            text-decoration: none !important;
            font-weight: 600;
            display: inline-block;
            margin-top: 10px;
        }
        .stat-card {
            background: linear-gradient(145deg, #1a1a2e 0%, #16213e 100%);
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            border: 1px solid #2a2a4a;
        }
        .stat-number {
            font-size: 2rem;
            font-weight: 700;
            color: #667eea;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize session state for seeker
    if 'seeker_resume_data' not in st.session_state:
        st.session_state.seeker_resume_data = None
    if 'seeker_matched_jobs' not in st.session_state:
        st.session_state.seeker_matched_jobs = None
    
    # Header
    st.markdown(f"""
    <div class="seeker-header">
        <h1>🔍 Job Seeker Dashboard</h1>
        <p>Welcome, {user['name']}! Upload your resume and find your dream job.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load jobs
    job_df = load_jobs()
    
    # Stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(job_df)}</div>
            <p>Jobs Available</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{job_df['Company Name'].nunique() if not job_df.empty else 0}</div>
            <p>Companies Hiring</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{user.get('login_count', 1)}</div>
            <p>Your Sessions</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # Resume upload section
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📄 Upload Your Resume")
        uploaded_file = st.file_uploader("Drop your PDF resume here", type=["pdf"], label_visibility="collapsed")
    
    with col2:
        if uploaded_file:
            st.success(f"✅ **{uploaded_file.name}** uploaded!")
            if st.button("🔍 Analyze Resume & Find Jobs", type="primary", use_container_width=True):
                with st.spinner("🤖 AI is analyzing your resume..."):
                    try:
                        pdf_reader = PdfReader(uploaded_file)
                        resume_text = ""
                        for page in pdf_reader.pages:
                            resume_text += page.extract_text() or ""
                        
                        if resume_text.strip():
                            result = extract_skills_and_roles(resume_text)
                            if result:
                                st.session_state.seeker_resume_data = result
                                st.success("✅ Analysis complete!")
                                st.rerun()
                            else:
                                st.error("Failed to analyze resume.")
                        else:
                            st.error("Could not extract text from PDF.")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
        else:
            st.info("👆 Upload your resume to get started")
    
    # Show results if analysis is complete
    if st.session_state.seeker_resume_data:
        data = st.session_state.seeker_resume_data
        
        st.divider()
        st.markdown("### 👤 Your Profile Analysis")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### 🔧 Technical Skills")
            tech_skills = data.get('technical_skills', [])
            if tech_skills:
                skills_html = " ".join([f'<span class="skill-tag">{skill}</span>' for skill in tech_skills])
                st.markdown(skills_html, unsafe_allow_html=True)
        
        with col2:
            st.markdown("#### 💡 Soft Skills")
            soft_skills = data.get('soft_skills', [])
            if soft_skills:
                skills_html = " ".join([f'<span class="skill-tag">{skill}</span>' for skill in soft_skills])
                st.markdown(skills_html, unsafe_allow_html=True)
        
        with col3:
            st.markdown("#### 📈 Profile Summary")
            st.markdown(f"**Experience:** {data.get('experience_years', 'Unknown')}")
            st.markdown(f"**Education:** {data.get('education', 'Unknown')}")
            for role in data.get('recommended_roles', [])[:3]:
                st.markdown(f"• {role}")
        
        # Job Matching
        st.divider()
        st.markdown("### 💼 Matching Jobs")
        
        all_skills = data.get('technical_skills', []) + data.get('soft_skills', [])
        user_exp = data.get('experience_years', '')
        
        if all_skills and not job_df.empty:
            matched_jobs = match_jobs_advanced(all_skills, user_exp, job_df)
            
            if matched_jobs:
                # Salary Insights
                salary_insights = get_salary_insights(matched_jobs, user_exp)
                if salary_insights:
                    st.markdown("#### 💰 Salary Insights")
                    scol1, scol2, scol3 = st.columns(3)
                    with scol1:
                        st.metric("Expected Min", f"₹{salary_insights['expected_min']:,}")
                    with scol2:
                        st.metric("Expected Max", f"₹{salary_insights['expected_max']:,}")
                    with scol3:
                        st.metric("Based on", f"{salary_insights['sample_size']} jobs")
                
                st.divider()
                
                # Filters
                st.markdown("#### 🔍 Filter Jobs")
                fcol1, fcol2, fcol3 = st.columns(3)
                
                with fcol1:
                    min_score = st.slider("Min Match Score", 0, 100, 20)
                with fcol2:
                    locations = ['All'] + sorted(job_df['Location'].unique().tolist())
                    selected_location = st.selectbox("Location", locations)
                with fcol3:
                    industries = ['All'] + sorted(job_df['Industry'].dropna().unique().tolist())
                    selected_industry = st.selectbox("Industry", industries)
                
                # Filter jobs
                filtered_jobs = [
                    job for job in matched_jobs
                    if job['Match Score'] >= min_score
                    and (selected_location == 'All' or job['Location'] == selected_location)
                    and (selected_industry == 'All' or job['Industry'] == selected_industry)
                ]
                
                st.markdown(f"**Showing {len(filtered_jobs)} matching jobs**")
                
                # Display jobs
                for job in filtered_jobs[:15]:
                    score = job['Match Score']
                    score_class = "match-score" if score >= 60 else ("match-score match-score-med" if score >= 40 else "match-score match-score-low")
                    
                    st.markdown(f"""
                    <div class="job-card">
                        <div style="display: flex; justify-content: space-between; align-items: start;">
                            <div>
                                <h3>{job['Job Title']}</h3>
                                <p>🏢 {job['Company Name']} • 📍 {job['Location']}</p>
                                <p>💰 {job['Salary Range']} • 📅 {job['Experience Years']}</p>
                            </div>
                            <div>
                                <span class="{score_class}">{score}% Match</span>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    with st.expander("📋 View Details & Apply"):
                        dcol1, dcol2 = st.columns(2)
                        
                        with dcol1:
                            st.write(f"**Description:** {job['Job Description']}")
                            st.markdown("**✅ Matching Skills:**")
                            if job['Matching Skills']:
                                match_html = " ".join([f'<span class="skill-tag-match">{s}</span>' for s in job['Matching Skills']])
                                st.markdown(match_html, unsafe_allow_html=True)
                        
                        with dcol2:
                            st.write(f"**Benefits:** {job['Benefits']}")
                            st.markdown("**❌ Skills to Learn:**")
                            if job['Missing Skills']:
                                miss_html = " ".join([f'<span class="skill-tag-missing">{s}</span>' for s in job['Missing Skills'][:5]])
                                st.markdown(miss_html, unsafe_allow_html=True)
                        
                        st.divider()
                        st.markdown(f"""
                        <a href="{job['Apply URL']}" target="_blank" class="apply-btn">🚀 Apply Now</a>
                        <a href="{job['Company Website']}" target="_blank" style="margin-left: 15px; color: #667eea;">🌐 Company Website</a>
                        """, unsafe_allow_html=True)
                
                # Download button
                st.divider()
                df_download = pd.DataFrame(filtered_jobs)
                csv = df_download.to_csv(index=False)
                st.download_button(
                    "📥 Download Matched Jobs (CSV)",
                    csv,
                    "matched_jobs.csv",
                    "text/csv",
                    use_container_width=True
                )
                
                # Career Path
                st.divider()
                st.markdown("### 🚀 Career Growth Path")
                
                recommended_roles = data.get('recommended_roles', [])
                if recommended_roles:
                    career_path = get_career_path(recommended_roles[0])
                    
                    ccol1, ccol2 = st.columns(2)
                    with ccol1:
                        st.markdown("#### 📈 Next Career Steps")
                        for i, role in enumerate(career_path.get('next_roles', [])[:4], 1):
                            st.markdown(f"{i}. **{role}**")
                    
                    with ccol2:
                        st.markdown("#### 🎯 Skills to Develop")
                        for skill in career_path.get('skills_to_learn', [])[:5]:
                            st.markdown(f"• {skill}")
        
        # Reset button
        st.divider()
        if st.button("🔄 Upload New Resume", use_container_width=True):
            st.session_state.seeker_resume_data = None
            st.session_state.seeker_matched_jobs = None
            st.rerun()
