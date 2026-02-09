"""
Jobsoo - AI Job Recommendation & Apply Portal
Main application with Google OAuth authentication and role-based routing
"""

import streamlit as st
import os
from dotenv import load_dotenv

# Import modules
from auth import (
    init_session_state, 
    login_user, 
    logout_user, 
    is_authenticated, 
    get_current_user, 
    get_user_role,
    get_google_auth_url,
    exchange_code_for_token,
    get_user_info,
    demo_login
)
from email_service import send_welcome_email
from seeker_dashboard import render_seeker_dashboard
from provider_dashboard import render_provider_dashboard

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Jobsoo - Job Recommendation Portal",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
init_session_state()

# Check for OAuth callback
query_params = st.query_params
if 'code' in query_params and 'state' in query_params:
    code = query_params['code']
    role = query_params['state']
    
    # Exchange code for token
    token_data = exchange_code_for_token(code)
    if token_data and 'access_token' in token_data:
        user_info = get_user_info(token_data['access_token'])
        if user_info:
            is_new = login_user(
                email=user_info.get('email', ''),
                name=user_info.get('name', 'User'),
                role=role,
                profile_pic=user_info.get('picture', ''),
                token_data=token_data
            )
            
            # Send welcome email for new users
            if is_new:
                send_welcome_email(
                    user_info.get('email', ''),
                    user_info.get('name', 'User'),
                    role
                )
            
            # Clear query params
            st.query_params.clear()
            st.rerun()


# Custom CSS
st.markdown("""
<style>
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Login page styles */
    .login-container {
        max-width: 800px;
        margin: 0 auto;
        padding: 40px;
    }
    .logo-header {
        text-align: center;
        margin-bottom: 40px;
    }
    .logo-header h1 {
        font-size: 4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .logo-header p {
        color: #888;
        font-size: 1.3rem;
        margin-top: 10px;
    }
    
    .role-card {
        background: linear-gradient(145deg, #1a1a2e 0%, #16213e 100%);
        border: 2px solid #2a2a4a;
        padding: 40px;
        border-radius: 20px;
        text-align: center;
        transition: all 0.3s ease;
        cursor: pointer;
        height: 100%;
    }
    .role-card:hover {
        border-color: #667eea;
        transform: translateY(-5px);
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.2);
    }
    .role-card .icon {
        font-size: 4rem;
        margin-bottom: 20px;
    }
    .role-card h2 {
        color: #fff;
        margin-bottom: 15px;
    }
    .role-card p {
        color: #a8a8c8;
        margin-bottom: 25px;
    }
    .role-card ul {
        text-align: left;
        color: #888;
        padding-left: 20px;
    }
    .role-card li {
        margin: 8px 0;
    }
    
    .google-btn {
        background: #4285F4;
        color: white !important;
        padding: 14px 30px;
        border-radius: 30px;
        font-weight: 600;
        font-size: 1rem;
        display: inline-flex;
        align-items: center;
        gap: 10px;
        text-decoration: none !important;
        transition: all 0.3s ease;
    }
    .google-btn:hover {
        background: #3367d6;
        transform: scale(1.05);
    }
    .google-btn img {
        width: 20px;
        height: 20px;
    }
    
    .features-section {
        background: linear-gradient(145deg, #0f0f1a 0%, #1a1a2e 100%);
        padding: 50px;
        border-radius: 20px;
        margin-top: 50px;
    }
    .feature-item {
        text-align: center;
        padding: 20px;
    }
    .feature-item .icon {
        font-size: 2.5rem;
        margin-bottom: 15px;
    }
    .feature-item h4 {
        color: #667eea;
        margin-bottom: 10px;
    }
    .feature-item p {
        color: #888;
        font-size: 0.9rem;
    }
    
    /* Navbar */
    .navbar {
        background: linear-gradient(145deg, #1a1a2e 0%, #16213e 100%);
        padding: 15px 30px;
        border-radius: 15px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 30px;
    }
    .navbar-brand {
        font-size: 1.5rem;
        font-weight: 700;
        color: #667eea;
    }
    .navbar-user {
        display: flex;
        align-items: center;
        gap: 15px;
    }
    .navbar-user img {
        width: 40px;
        height: 40px;
        border-radius: 50%;
    }
    .navbar-user span {
        color: #fff;
    }
</style>
""", unsafe_allow_html=True)


def render_login_page():
    """Render the login/landing page."""
    
    # Logo and header
    st.markdown("""
    <div class="logo-header">
        <h1>🚀 Jobsoo</h1>
        <p>AI-Powered Job Recommendation & Apply Portal</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### Choose Your Role to Get Started")
    st.markdown("")
    
    # Role selection cards
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="role-card">
            <div class="icon">🔍</div>
            <h2>Job Seeker</h2>
            <p>Find your dream job with AI-powered matching</p>
            <ul>
                <li>Upload resume for AI analysis</li>
                <li>Get personalized job matches</li>
                <li>View salary insights</li>
                <li>Apply directly to jobs</li>
                <li>Track career growth</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("")
        
        # Check if Google OAuth is configured
        google_client_id = os.getenv("GOOGLE_CLIENT_ID")
        
        if google_client_id:
            auth_url = get_google_auth_url("seeker")
            st.markdown(f"""
            <div style="text-align: center; margin-top: 20px;">
                <a href="{auth_url}" class="google-btn">
                    <img src="https://www.google.com/favicon.ico" alt="Google">
                    Sign in with Google
                </a>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Demo login form
            st.markdown("#### 📧 Enter Email to Continue")
            seeker_email = st.text_input("Email Address", key="seeker_email", placeholder="your.email@gmail.com")
            seeker_name = st.text_input("Your Name", key="seeker_name", placeholder="John Doe")
            
            if st.button("🔍 Continue as Job Seeker", type="primary", use_container_width=True, key="seeker_btn"):
                if seeker_email and seeker_name:
                    is_new = demo_login(seeker_email, seeker_name, "seeker")
                    if is_new:
                        send_welcome_email(seeker_email, seeker_name, "seeker")
                        st.success("🎉 Welcome email sent!")
                    st.rerun()
                else:
                    st.error("Please enter both email and name")
    
    with col2:
        st.markdown("""
        <div class="role-card">
            <div class="icon">📝</div>
            <h2>Job Provider</h2>
            <p>Post jobs and find qualified candidates</p>
            <ul>
                <li>Post unlimited job listings</li>
                <li>Reach qualified candidates</li>
                <li>Manage your postings</li>
                <li>Edit or remove jobs</li>
                <li>Track applications</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("")
        
        if google_client_id:
            auth_url = get_google_auth_url("provider")
            st.markdown(f"""
            <div style="text-align: center; margin-top: 20px;">
                <a href="{auth_url}" class="google-btn">
                    <img src="https://www.google.com/favicon.ico" alt="Google">
                    Sign in with Google
                </a>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Demo login form
            st.markdown("#### 📧 Enter Email to Continue")
            provider_email = st.text_input("Email Address", key="provider_email", placeholder="your.email@gmail.com")
            provider_name = st.text_input("Your Name / Company", key="provider_name", placeholder="HR Manager / Tech Corp")
            
            if st.button("📝 Continue as Job Provider", type="primary", use_container_width=True, key="provider_btn"):
                if provider_email and provider_name:
                    is_new = demo_login(provider_email, provider_name, "provider")
                    if is_new:
                        send_welcome_email(provider_email, provider_name, "provider")
                        st.success("🎉 Welcome email sent!")
                    st.rerun()
                else:
                    st.error("Please enter both email and name")
    
    # Features section
    st.markdown("---")
    st.markdown("""
    <div class="features-section">
        <h3 style="text-align: center; color: #fff; margin-bottom: 30px;">✨ Why Choose Jobsoo?</h3>
    </div>
    """, unsafe_allow_html=True)
    
    f1, f2, f3, f4 = st.columns(4)
    
    with f1:
        st.markdown("""
        <div class="feature-item">
            <div class="icon">🤖</div>
            <h4>AI-Powered</h4>
            <p>Smart resume analysis and job matching</p>
        </div>
        """, unsafe_allow_html=True)
    
    with f2:
        st.markdown("""
        <div class="feature-item">
            <div class="icon">💼</div>
            <h4>100+ Jobs</h4>
            <p>From top companies across industries</p>
        </div>
        """, unsafe_allow_html=True)
    
    with f3:
        st.markdown("""
        <div class="feature-item">
            <div class="icon">💰</div>
            <h4>Salary Insights</h4>
            <p>Know your market value</p>
        </div>
        """, unsafe_allow_html=True)
    
    with f4:
        st.markdown("""
        <div class="feature-item">
            <div class="icon">🚀</div>
            <h4>Direct Apply</h4>
            <p>One-click applications</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 20px;">
        <p>© 2024 Jobsoo Portal | AI-Powered Job Recommendations</p>
        <p style="font-size: 0.8rem;">Made with ❤️ for job seekers and employers</p>
    </div>
    """, unsafe_allow_html=True)


def render_navbar(user, role):
    """Render the navigation bar for logged-in users."""
    
    profile_pic = user.get('profile_pic', '')
    profile_html = f'<img src="{profile_pic}" alt="Profile">' if profile_pic else '👤'
    
    role_badge = "🔍 Job Seeker" if role == "seeker" else "📝 Job Provider"
    
    st.markdown(f"""
    <div class="navbar">
        <div class="navbar-brand">🚀 Jobsoo</div>
        <div class="navbar-user">
            <span>{role_badge}</span>
            <span style="color: #667eea;">|</span>
            <span>{user['name']}</span>
            {f'<img src="{profile_pic}" alt="Profile">' if profile_pic else ''}
        </div>
    </div>
    """, unsafe_allow_html=True)


# Main app logic
if is_authenticated():
    user = get_current_user()
    role = get_user_role()
    
    # Render navbar
    render_navbar(user, role)
    
    # Sidebar with logout
    with st.sidebar:
        st.markdown(f"### 👤 {user['name']}")
        st.markdown(f"📧 {user['email']}")
        st.markdown(f"🏷️ {'Job Seeker' if role == 'seeker' else 'Job Provider'}")
        st.divider()
        
        if st.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.rerun()
    
    # Render appropriate dashboard
    if role == "seeker":
        render_seeker_dashboard(user)
    else:
        render_provider_dashboard(user)

else:
    # Show login page
    render_login_page()
