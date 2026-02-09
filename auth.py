"""
Authentication Module for Jobsoo Portal
Handles Google OAuth 2.0 and user session management
"""

import streamlit as st
import json
import os
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

# OAuth Configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
REDIRECT_URI = "http://localhost:8520"

# OAuth Scopes - includes Gmail for sending emails
SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/gmail.send"
]

# User data file
USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
TOKENS_FILE = os.path.join(os.path.dirname(__file__), 'user_tokens.json')


def load_users():
    """Load users from JSON file."""
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {"seekers": {}, "providers": {}}


def save_users(users):
    """Save users to JSON file."""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def load_tokens():
    """Load OAuth tokens from JSON file."""
    if os.path.exists(TOKENS_FILE):
        with open(TOKENS_FILE, 'r') as f:
            return json.load(f)
    return {}


def save_tokens(tokens):
    """Save OAuth tokens to JSON file."""
    with open(TOKENS_FILE, 'w') as f:
        json.dump(tokens, f, indent=2)


def save_user_token(email: str, token_data: dict):
    """Save token for a specific user."""
    tokens = load_tokens()
    tokens[email] = {
        "access_token": token_data.get("access_token"),
        "refresh_token": token_data.get("refresh_token"),
        "expires_in": token_data.get("expires_in"),
        "token_type": token_data.get("token_type"),
        "saved_at": datetime.now().isoformat()
    }
    save_tokens(tokens)


def get_user_token(email: str):
    """Get stored token for a user."""
    tokens = load_tokens()
    return tokens.get(email)


def register_user(email: str, name: str, role: str, profile_pic: str = ""):
    """
    Register a new user or update existing user.
    
    Returns: (is_new_user, user_data)
    """
    users = load_users()
    role_key = "seekers" if role == "seeker" else "providers"
    
    is_new = email not in users[role_key]
    
    users[role_key][email] = {
        "name": name,
        "email": email,
        "role": role,
        "profile_pic": profile_pic,
        "created_at": users[role_key].get(email, {}).get("created_at", datetime.now().isoformat()),
        "last_login": datetime.now().isoformat(),
        "login_count": users[role_key].get(email, {}).get("login_count", 0) + 1
    }
    
    save_users(users)
    return is_new, users[role_key][email]


def get_google_auth_url(role: str):
    """Generate Google OAuth URL with Gmail scope."""
    if not GOOGLE_CLIENT_ID:
        return None
    
    # Build scope string
    scope_str = "%20".join([s.replace(":", "%3A").replace("/", "%2F") for s in SCOPES])
    
    # Google OAuth URL
    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={GOOGLE_CLIENT_ID}&"
        f"redirect_uri={REDIRECT_URI}&"
        "response_type=code&"
        f"scope={scope_str}&"
        f"state={role}&"
        "access_type=offline&"
        "prompt=consent"
    )
    return auth_url


def exchange_code_for_token(code: str):
    """Exchange authorization code for access token."""
    token_url = "https://oauth2.googleapis.com/token"
    
    data = {
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code"
    }
    
    try:
        response = requests.post(token_url, data=data)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Token exchange failed: {response.text}")
    except Exception as e:
        print(f"Token exchange error: {e}")
    return None


def get_user_info(access_token: str):
    """Get user info from Google."""
    user_info_url = "https://www.googleapis.com/oauth2/v2/userinfo"
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(user_info_url, headers=headers)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"User info error: {e}")
    return None


def refresh_access_token(refresh_token: str):
    """Refresh an expired access token."""
    token_url = "https://oauth2.googleapis.com/token"
    
    data = {
        "refresh_token": refresh_token,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "grant_type": "refresh_token"
    }
    
    try:
        response = requests.post(token_url, data=data)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Token refresh error: {e}")
    return None


def init_session_state():
    """Initialize session state variables."""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'access_token' not in st.session_state:
        st.session_state.access_token = None


def login_user(email: str, name: str, role: str, profile_pic: str = "", token_data: dict = None):
    """Log in a user and set session state."""
    is_new, user_data = register_user(email, name, role, profile_pic)
    
    # Save OAuth token if provided
    if token_data:
        save_user_token(email, token_data)
        st.session_state.access_token = token_data.get('access_token')
    
    st.session_state.authenticated = True
    st.session_state.user = user_data
    st.session_state.role = role
    
    return is_new


def logout_user():
    """Log out the current user."""
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.role = None
    st.session_state.access_token = None


def is_authenticated():
    """Check if user is authenticated."""
    return st.session_state.get('authenticated', False)


def get_current_user():
    """Get current logged in user."""
    return st.session_state.get('user', None)


def get_user_role():
    """Get current user's role."""
    return st.session_state.get('role', None)


def get_current_access_token():
    """Get current user's access token."""
    return st.session_state.get('access_token', None)


def demo_login(email: str, name: str, role: str):
    """
    Demo login without Google OAuth.
    Use this when Google credentials are not configured.
    """
    is_new = login_user(email, name, role)
    return is_new
