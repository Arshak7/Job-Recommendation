"""
Email Service for Jobsoo Portal
Uses Gmail SMTP for sending welcome emails
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

# Email configuration from environment
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")


def send_email_smtp(to: str, subject: str, html_content: str):
    """
    Send email using Gmail SMTP.
    
    Args:
        to: Recipient email
        subject: Email subject
        html_content: HTML email body
    
    Returns:
        True if sent successfully, False otherwise
    """
    if not SMTP_EMAIL or not SMTP_PASSWORD:
        print("Email credentials not configured. Skipping email.")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"Jobsoo Portal <{SMTP_EMAIL}>"
        msg['To'] = to
        msg.attach(MIMEText(html_content, 'html'))
        
        # Connect and send
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email sent to {to}")
        return True
        
    except Exception as e:
        print(f"❌ Email failed: {e}")
        return False


def send_welcome_email(to_email: str, user_name: str, role: str):
    """
    Send welcome email to new users.
    
    Args:
        to_email: Recipient email address
        user_name: User's name
        role: 'seeker' or 'provider'
    """
    role_text = "Job Seeker" if role == "seeker" else "Job Provider"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f5f5f5; padding: 20px; margin: 0; }}
            .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px; text-align: center; }}
            .header h1 {{ color: white; margin: 0; font-size: 28px; }}
            .header p {{ color: rgba(255,255,255,0.9); margin: 10px 0 0 0; }}
            .content {{ padding: 40px; }}
            .content h2 {{ color: #333; margin-top: 0; }}
            .role-badge {{ display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 8px 20px; border-radius: 25px; font-weight: 600; }}
            .features {{ background: #f8f9fa; padding: 20px; border-radius: 12px; margin: 20px 0; }}
            .features li {{ margin: 10px 0; color: #555; }}
            .cta-button {{ display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white !important; padding: 15px 30px; border-radius: 25px; text-decoration: none; font-weight: 600; margin: 20px 0; }}
            .footer {{ background: #f8f9fa; padding: 20px; text-align: center; color: #888; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 Welcome to Jobsoo!</h1>
                <p>Job Recommendation & Apply Portal</p>
            </div>
            <div class="content">
                <h2>Hello, {user_name}! 👋</h2>
                <p>Thank you for joining <strong>Jobsoo</strong> - your AI-powered job recommendation platform!</p>
                
                <p>You've registered as a: <span class="role-badge">{role_text}</span></p>
                
                <div class="features">
                    <h3>{"🔍 What you can do as a Job Seeker:" if role == "seeker" else "📝 What you can do as a Job Provider:"}</h3>
                    <ul>
                        {"<li>Upload your resume for AI analysis</li><li>Get personalized job recommendations</li><li>View salary insights</li><li>Apply directly to jobs</li><li>Track your career growth</li>" if role == "seeker" else "<li>Post new job openings</li><li>Manage your job listings</li><li>Reach qualified candidates</li><li>Edit or remove postings</li><li>Track applications</li>"}
                    </ul>
                </div>
                
                <p>Start exploring now!</p>
                <a href="http://localhost:8520" class="cta-button">Go to Dashboard →</a>
            </div>
            <div class="footer">
                <p>© 2024 Jobsoo Portal | AI-Powered Job Recommendations</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    subject = f"🚀 Welcome to Jobsoo - {role_text}!"
    return send_email_smtp(to_email, subject, html_content)


def send_job_posted_notification(to_email: str, job_title: str, company_name: str):
    """Send notification when a job is posted."""
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f5f5f5; padding: 20px; margin: 0; }}
            .container {{ max-width: 500px; margin: 0 auto; background: white; border-radius: 12px; padding: 40px; text-align: center; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
            .icon {{ font-size: 48px; margin-bottom: 20px; }}
            h2 {{ color: #333; }}
            .job-info {{ background: #f0f4ff; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="icon">✅</div>
            <h2>Job Posted Successfully!</h2>
            <div class="job-info">
                <p style="font-size: 1.2rem; font-weight: 600; margin: 5px 0;">{job_title}</p>
                <p style="margin: 5px 0;">at {company_name}</p>
            </div>
            <p style="color: #666;">Your job listing is now live on Jobsoo!</p>
        </div>
    </body>
    </html>
    """
    
    subject = f"✅ Job Posted: {job_title}"
    return send_email_smtp(to_email, subject, html_content)
