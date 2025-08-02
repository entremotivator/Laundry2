import streamlit as st
import pandas as pd
import numpy as np
import requests
import weasyprint
# from vapi_python import Vapi  # Commented out to avoid installation issues
import gspread
from google.oauth2.service_account import Credentials
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode
import json
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import csv
import io
import hashlib
import threading
import time
import asyncio
from concurrent.futures import ThreadPoolExecutor
import queue
import uuid
import os
import sys
from typing import Dict, List, Optional, Any

# Mock Vapi class for demonstration purposes
class Vapi:
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def start(self, **kwargs):
        return {"status": "mock_call_started", "call_id": str(uuid.uuid4())}

# --- SUPPRESS AUDIO ERRORS ---
# Set environment variables to suppress ALSA errors
os.environ['ALSA_PCM_CARD'] = '-1'
os.environ['ALSA_PCM_DEVICE'] = '-1'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PULSE_RUNTIME_PATH'] = '/tmp/pulse-dummy'

# Redirect stderr to suppress ALSA warnings
import contextlib
from io import StringIO

@contextlib.contextmanager
def suppress_audio_errors():
    """Context manager to suppress audio-related errors"""
    old_stderr = sys.stderr
    sys.stderr = StringIO()
    try:
        yield
    finally:
        sys.stderr = old_stderr

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="🧼 Lil J’s Ai Auto Laundry Pro", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- UTILITY FUNCTIONS USING ALL LIBRARIES ---
def calculate_analytics_with_numpy(data):
    """Use numpy for advanced analytics calculations"""
    if not data:
        return {}
    
    values = np.array([float(item.get('amount', 0)) for item in data])
    return {
        'mean': np.mean(values),
        'std': np.std(values),
        'median': np.median(values),
        'total': np.sum(values),
        'percentile_75': np.percentile(values, 75),
        'percentile_25': np.percentile(values, 25)
    }

def fetch_external_data_with_requests(url=None):
    """Use requests library for external API calls"""
    try:
        if not url:
            url = "https://api.exchangerate-api.com/v4/latest/USD"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

def generate_pdf_report_with_weasyprint(html_content, filename):
    """Use WeasyPrint to generate PDF reports"""
    try:
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>CRM Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #2E86AB; }}
                .header {{ border-bottom: 2px solid #2E86AB; padding-bottom: 10px; }}
                .content {{ margin-top: 20px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🧼 Lil J’s Ai Auto Laundry</h1>
                <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            <div class="content">
                {html_content}
            </div>
        </body>
        </html>
        """
        
        pdf_path = f"/tmp/{filename}.pdf"
        weasyprint.HTML(string=html_template).write_pdf(pdf_path)
        return pdf_path
    except Exception as e:
        return f"Error generating PDF: {str(e)}"

def process_dataframe_with_pandas(data):
    """Use pandas for advanced data processing"""
    if not data:
        return pd.DataFrame()
    
    df = pd.DataFrame(data)
    if 'amount' in df.columns:
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        df['amount_category'] = pd.cut(df['amount'],
                                      bins=[0, 50, 100, 200, float('inf')],
                                      labels=['Low', 'Medium', 'High', 'Premium'])
    
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df['month'] = df['date'].dt.month
        df['year'] = df['date'].dt.year
        df['day_of_week'] = df['date'].dt.day_name()
    
    return df

# --- DEMO ACCOUNTS ---
DEMO_ACCOUNTS = {
    "admin": {"password": "admin123", "role": "Admin", "team": "Management", "name": "John Admin"},
    "manager1": {"password": "manager123", "role": "Manager", "team": "Operations", "name": "Sarah Manager"},
    "agent1": {"password": "agent123", "role": "Agent", "team": "Customer Service", "name": "Mike Agent"},
    "supervisor1": {"password": "super123", "role": "Supervisor", "team": "Quality Control", "name": "Emma Supervisor"},
    "demo": {"password": "demo123", "role": "Demo User", "team": "Demo", "name": "Demo User"}
}

# --- TEAM STRUCTURE ---
TEAM_STRUCTURE = {
    "Management": {
        "team_lead": "John Admin",
        "members": [
            {"name": "John Admin", "role": "Admin", "status": "Active", "login": "admin"},
            {"name": "Lisa Director", "role": "Director", "status": "Active", "login": "director1"},
            {"name": "Robert VP", "role": "Vice President", "status": "Active", "login": "vp1"},
            {"name": "Maria CFO", "role": "CFO", "status": "Active", "login": "cfo1"},
            {"name": "David CTO", "role": "CTO", "status": "Active", "login": "cto1"}
        ]
    },
    "Operations": {
        "team_lead": "Sarah Manager",
        "members": [
            {"name": "Sarah Manager", "role": "Operations Manager", "status": "Active", "login": "manager1"},
            {"name": "Tom Operator", "role": "Senior Operator", "status": "Active", "login": "op1"},
            {"name": "Jenny Coordinator", "role": "Coordinator", "status": "Active", "login": "coord1"},
            {"name": "Paul Scheduler", "role": "Scheduler", "status": "Active", "login": "sched1"},
            {"name": "Anna Logistics", "role": "Logistics", "status": "Active", "login": "log1"}
        ]
    },
    "Customer Service": {
        "team_lead": "Mike Agent",
        "members": [
            {"name": "Mike Agent", "role": "Senior Agent", "status": "Active", "login": "agent1"},
            {"name": "Kelly Support", "role": "Support Agent", "status": "Active", "login": "support1"},
            {"name": "Chris Helper", "role": "Customer Helper", "status": "Active", "login": "helper1"},
            {"name": "Nina Assistant", "role": "Assistant", "status": "Active", "login": "assist1"},
            {"name": "Ryan Specialist", "role": "Specialist", "status": "Active", "login": "spec1"}
        ]
    }
}

# --- HARDCODED CREDENTIALS ---
DEFAULT_CUSTOMERS_SHEET = "https://docs.google.com/spreadsheets/d/1LZvUQwceVE1dyCjaNod0DPOhHaIGLLBqomCDgxiWuBg/edit?gid=392374958#gid=392374958"
DEFAULT_N8N_WEBHOOK = "https://agentonline-u29564.vm.elestio.app/webhook/f4927f0d-167b-4ab0-94d2-87d4c373f9e9"
HARDCODED_INVOICES_SHEET = "https://docs.google.com/spreadsheets/d/1LZvUQwceVE1dyCjaNod0DPOhHaIGLLBqomCDgxiWuBg/edit?gid=1234567890#gid=1234567890"
PRICE_LIST_SHEET = "https://docs.google.com/spreadsheets/d/1WeDpcSNnfCrtx4F3bBC9osigPkzy3LXybRO6jpN7BXE/edit?usp=drivesdk"

# --- REAL AI ASSISTANT ID (SINGLE ID FOR ALL ASSISTANTS) ---
REAL_ASSISTANT_ID = "04b80e02-9615-4c06-9424-93b4b1e2cdc9"

# --- AI ASSISTANT CONFIGURATIONS WITH PROVIDED IDs ---
AI_ASSISTANTS = {
    "Agent Social": {
        "id": "bf161516-6d88-490c-972e-274098a6b51a",
        "assistant_id": "431f1dc9-4888-41e6-933c-4fa2e97d34d6",
        "name": "Agent Social",
        "description": "Expert in social media management, customer engagement, and building online community presence.",
        "category": "Social Media",
        "priority": 1,
        "skills": ["Social Media Management", "Community Building", "Content Creation", "Customer Engagement"],
        "languages": ["English", "Spanish"],
        "availability": "24/7",
        "context": "agent_social"
    },
    "Agent Mindset": {
        "id": "4fe7083e-2f28-4502-b6bf-4ae6ea71a8f4",
        "assistant_id": "431f1dc9-4888-41e6-933c-4fa2e97d34d6",
        "name": "Agent Mindset",
        "description": "Specialized in mindset coaching, motivation, and personal development guidance.",
        "category": "Coaching",
        "priority": 2,
        "skills": ["Mindset Coaching", "Motivation", "Personal Development", "Goal Setting"],
        "languages": ["English"],
        "availability": "Business Hours",
        "context": "agent_mindset"
    },
    "Agent Blogger": {
        "id": "f8ef1ad5-5281-42f1-ae69-f94ff7acb453",
        "assistant_id": "431f1dc9-4888-41e6-933c-4fa2e97d34d6",
        "name": "Agent Blogger",
        "description": "Comprehensive knowledge of content creation, blogging strategies, and digital marketing.",
        "category": "Content",
        "priority": 1,
        "skills": ["Content Writing", "Blog Strategy", "SEO", "Digital Marketing"],
        "languages": ["English", "Spanish"],
        "availability": "Extended Hours",
        "context": "agent_blogger"
    },
    "Agent Grant": {
        "id": "7673e69d-170b-4319-bdf4-e74e5370e98a",
        "assistant_id": "431f1dc9-4888-41e6-933c-4fa2e97d34d6",
        "name": "Agent Grant",
        "description": "Efficiently manages grant applications, funding opportunities, and proposal writing.",
        "category": "Funding",
        "priority": 3,
        "skills": ["Grant Writing", "Funding Research", "Proposal Development", "Application Management"],
        "languages": ["English"],
        "availability": "24/7",
        "context": "agent_grant"
    },
    "Customer Support": {
        "id": REAL_ASSISTANT_ID,
        "name": "Customer Support Specialist",
        "description": "Expert in resolving customer issues, handling complaints, and providing technical support with empathy and professionalism.",
        "category": "Support",
        "priority": 1,
        "skills": ["Problem Resolution", "Technical Support", "Customer Relations", "Complaint Handling"],
        "languages": ["English", "Spanish"],
        "availability": "24/7",
        "context": "customer_support"
    },
    "Sales Assistant": {
        "id": REAL_ASSISTANT_ID,
        "name": "Sales Development Representative",
        "description": "Specialized in lead qualification, product demonstrations, and converting prospects into customers.",
        "category": "Sales",
        "priority": 2,
        "skills": ["Lead Qualification", "Product Demo", "Sales Conversion", "CRM Management"],
        "languages": ["English"],
        "availability": "Business Hours",
        "context": "sales_assistant"
    }
}

# --- ENHANCED AI PHONE SYSTEM MANAGER (AUDIO-FIXED) ---
class AudioFixedAIPhoneSystem:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = None
        self.active_calls = {}
        self.call_history = []
        self.call_logs = []
        self.call_analytics = {
            'total_calls': 0,
            'successful_calls': 0,
            'failed_calls': 0,
            'outbound_calls': 0,
            'server_calls': 0,
            'average_duration': 0,
            'assistant_usage': {}
        }
        self.thread_pool = ThreadPoolExecutor(max_workers=5)
        self.monitoring_active = False
        self.call_queue = queue.Queue()
        
    def initialize_system(self) -> tuple[bool, str]:
        """Initialize the AI phone system with audio error suppression"""
        try:
            with suppress_audio_errors():
                self.client = Vapi(api_key=self.api_key)
                self._start_monitoring()
                self._log_event("Audio-Fixed AI Phone System initialized successfully")
                return True, "Audio-Fixed AI Phone System initialized successfully"
        except Exception as e:
            error_msg = f"Failed to initialize AI phone system: {str(e)}"
            self._log_event(error_msg, "ERROR")
            return False, error_msg
    
    def start_outbound_call(self, phone_number: str, assistant_type: str = "Customer Support",
                           context: Dict = None, user_info: Dict = None) -> tuple[bool, str]:
        """Start an outbound call to a phone number (server-side, no local audio)"""
        try:
            if not self.client:
                return False, "AI Phone System not initialized"
            
            if not phone_number:
                return False, "Phone number is required for outbound calls"
            
            assistant_config = AI_ASSISTANTS.get(assistant_type)
            if not assistant_config:
                return False, f"Assistant type '{assistant_type}' not found"
            
            # Prepare call parameters for outbound call (server-side)
            call_params = {
                "assistant_id": assistant_config["id"],
                "phone_number_id": phone_number
            }
            
            # Add assistant overrides with context
            if context or user_info:
                overrides = {}
                if context:
                    overrides["variableValues"] = context
                if user_info:
                    overrides["context"] = f"Outbound call to: {phone_number} | User: {user_info.get('name', 'Unknown')} | Assistant Context: {assistant_config['context']}"
                
                call_params["assistant_overrides"] = overrides
            
            # Start the outbound call with audio error suppression
            with suppress_audio_errors():
                call_response = self.client.start(**call_params)
                
            call_id = str(uuid.uuid4())
            
            # Track the call
            call_record = {
                'call_id': call_id,
                'call_type': 'outbound',
                'phone_number': phone_number,
                'assistant_type': assistant_type,
                'assistant_name': assistant_config['name'],
                'status': 'active',
                'start_time': datetime.now(),
                'context': context or {},
                'user_info': user_info or {},
                'vapi_response': str(call_response)
            }
            
            self.active_calls[call_id] = call_record
            self.call_history.append(call_record.copy())
            
            # Update analytics
            self.call_analytics['total_calls'] += 1
            self.call_analytics['outbound_calls'] += 1
            self.call_analytics['assistant_usage'][assistant_type] = \
                self.call_analytics['assistant_usage'].get(assistant_type, 0) + 1
            
            self._log_event(f"Outbound call started: {call_id} to {phone_number} with {assistant_config['name']}")
            
            return True, f"Outbound call started successfully to {phone_number} (ID: {call_id})"
            
        except Exception as e:
            self.call_analytics['failed_calls'] += 1
            error_msg = f"Failed to start outbound call: {str(e)}"
            self._log_event(error_msg, "ERROR")
            return False, error_msg
    
    def create_server_call_link(self, assistant_type: str = "Customer Support",
                               context: Dict = None, user_info: Dict = None) -> tuple[bool, str, str]:
        """Create a server-side call link that can be shared (no local audio required)"""
        try:
            if not self.client:
                return False, "AI Phone System not initialized", ""
            
            assistant_config = AI_ASSISTANTS.get(assistant_type)
            if not assistant_config:
                return False, f"Assistant type '{assistant_type}' not found", ""
            
            # Create a unique call session
            call_id = str(uuid.uuid4())
            
            # Prepare call configuration
            call_config = {
                "assistant_id": assistant_config["id"],
                "call_type": "server_link",
                "session_id": call_id
            }
            
            # Add context if provided
            if context or user_info:
                overrides = {}
                if context:
                    overrides["variableValues"] = context
                if user_info:
                    overrides["context"] = f"Server call | User: {user_info.get('name', 'Unknown')} | Assistant Context: {assistant_config['context']}"
                
                call_config["assistant_overrides"] = overrides
            
            # Generate the server-side call URL
            # Note: Vapi's Python SDK does not directly expose a method to generate a shareable URL.
            # This typically involves constructing the URL based on Vapi's base URL and the call ID/assistant ID.
            # For demonstration, we'll construct a placeholder URL.
            # In a real application, you'd integrate with Vapi's webhook or API to get the actual shareable link.
            
            # Placeholder for Vapi's server-side call URL. Replace with actual Vapi endpoint if available.
            # This assumes a Vapi deployment where a URL like 'https://vapi.ai/call/{assistant_id}/{call_id}' would work.
            # You might need to consult Vapi's documentation or your specific Vapi deployment for the correct URL format.
            server_call_url = f"https://vapi.ai/call/{assistant_config['id']}/{call_id}" # This is a placeholder
            
            # Track the call
            call_record = {
                'call_id': call_id,
                'call_type': 'server_link',
                'phone_number': 'N/A',
                'assistant_type': assistant_type,
                'assistant_name': assistant_config['name'],
                'status': 'link_created',
                'start_time': datetime.now(),
                'context': context or {},
                'user_info': user_info or {},
                'server_call_url': server_call_url
            }
            
            self.active_calls[call_id] = call_record
            self.call_history.append(call_record.copy())
            
            # Update analytics
            self.call_analytics['total_calls'] += 1
            self.call_analytics['server_calls'] += 1
            self.call_analytics['assistant_usage'][assistant_type] = \
                self.call_analytics['assistant_usage'].get(assistant_type, 0) + 1
            
            self._log_event(f"Server call link created: {call_id} for {assistant_config['name']}")
            
            return True, f"Server call link created successfully (ID: {call_id})", server_call_url
            
        except Exception as e:
            self.call_analytics['failed_calls'] += 1
            error_msg = f"Failed to create server call link: {str(e)}"
            self._log_event(error_msg, "ERROR")
            return False, error_msg, ""

    def end_call(self, call_id: str) -> tuple[bool, str]:
        """End an active call"""
        try:
            if call_id not in self.active_calls:
                return False, "Call not found or already ended"
            
            call_record = self.active_calls.pop(call_id)
            call_record['status'] = 'ended'
            call_record['end_time'] = datetime.now()
            call_record['duration'] = (call_record['end_time'] - call_record['start_time']).total_seconds()
            
            # Update call history with final status and duration
            for i, record in enumerate(self.call_history):
                if record['call_id'] == call_id:
                    self.call_history[i] = call_record
                    break
            
            # Update analytics
            self.call_analytics['successful_calls'] += 1
            self._update_average_duration()
            
            self._log_event(f"Call ended: {call_id}")
            return True, f"Call {call_id} ended successfully"
        except Exception as e:
            error_msg = f"Failed to end call {call_id}: {str(e)}"
            self._log_event(error_msg, "ERROR")
            return False, error_msg

    def get_call_status(self, call_id: str) -> tuple[bool, str, Dict]:
        """Get the status of a specific call"""
        call_record = self.active_calls.get(call_id) or next((c for c in self.call_history if c['call_id'] == call_id), None)
        if call_record:
            return True, "Call status retrieved", call_record
        return False, "Call not found", {}

    def get_all_calls(self) -> List[Dict]:
        """Get a list of all active and historical calls"""
        return self.call_history

    def get_call_analytics(self) -> Dict:
        """Get overall call analytics"""
        self._update_average_duration()
        return self.call_analytics

    def _update_average_duration(self):
        durations = [c['duration'] for c in self.call_history if 'duration' in c]
        if durations:
            self.call_analytics['average_duration'] = sum(durations) / len(durations)
        else:
            self.call_analytics['average_duration'] = 0

    def _log_event(self, message: str, level: str = "INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.call_logs.append(log_entry)
        # In a real app, you'd write this to a log file or a logging service
        # print(log_entry) # For debugging

    def get_call_logs(self) -> List[str]:
        """Retrieve system logs"""
        return self.call_logs

    def _start_monitoring(self):
        if not self.monitoring_active:
            self.monitoring_active = True
            # Start a background thread for monitoring if needed
            # For Vapi, status updates are typically via webhooks, not polling
            # This method is more for internal state management or simulated polling
            self._log_event("Call monitoring started")

    def _stop_monitoring(self):
        self.monitoring_active = False
        self._log_event("Call monitoring stopped")

# --- GOOGLE SHEETS INTEGRATION ---
# Function to get Google Sheets credentials from Streamlit secrets
def get_gspread_credentials():
    try:
        # Try to get credentials from Streamlit secrets
        if hasattr(st, 'secrets') and 'gcp_service_account' in st.secrets:
            # Ensure all necessary keys are present
            required_keys = ["type", "project_id", "private_key_id", "private_key",
                             "client_email", "client_id", "auth_uri",
                             "token_uri", "auth_provider_x509_cert_url",
                             "client_x509_cert_url", "universe_domain"]
            
            creds_dict = {
                "type": st.secrets["gcp_service_account"]["type"],
                "project_id": st.secrets["gcp_service_account"]["project_id"],
                "private_key_id": st.secrets["gcp_service_account"]["private_key_id"],
                "private_key": st.secrets["gcp_service_account"]["private_key"].replace("\\n", "\n"),
                "client_email": st.secrets["gcp_service_account"]["client_email"],
                "client_id": st.secrets["gcp_service_account"]["client_id"],
                "auth_uri": st.secrets["gcp_service_account"]["auth_uri"],
                "token_uri": st.secrets["gcp_service_account"]["token_uri"],
                "auth_provider_x509_cert_url": st.secrets["gcp_service_account"]["auth_provider_x509_cert_url"],
                "client_x509_cert_url": st.secrets["gcp_service_account"]["client_x509_cert_url"],
                "universe_domain": st.secrets["gcp_service_account"]["universe_domain"]
            }
            
            # Validate that all required keys have non-empty values
            for key in required_keys:
                if not creds_dict.get(key):
                    st.error(f"Missing or empty Google Sheets credential: {key}")
                    return None

            return Credentials.from_service_account_info(creds_dict)
        else:
            # No secrets configured, return None
            return None
    except Exception as e:
        st.warning(f"Google Sheets credentials not available: {e}")
        return None

@st.cache_resource(ttl=3600) # Cache for 1 hour
def get_gspread_client():
    creds = get_gspread_credentials()
    if creds:
        try:
            scoped_credentials = creds.with_scopes([
                "https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive"
            ])
            return gspread.authorize(scoped_credentials)
        except Exception as e:
            st.error(f"Error authorizing gspread client: {e}")
            return None
    return None

@st.cache_data(ttl=600) # Cache for 10 minutes
def load_data_from_gsheet(sheet_url, worksheet_name=None):
    client = get_gspread_client()
    if not client:
        return pd.DataFrame()
    try:
        spreadsheet = client.open_by_url(sheet_url)
        if worksheet_name:
            worksheet = spreadsheet.worksheet(worksheet_name)
        else:
            worksheet = spreadsheet.get_worksheet(0) # Get the first worksheet by default
        
        data = worksheet.get_all_records()
        df = pd.DataFrame(data)
        return df
    except gspread.exceptions.SpreadsheetNotFound:
        st.error(f"Google Sheet not found at URL: {sheet_url}")
        return pd.DataFrame()
    except gspread.exceptions.WorksheetNotFound:
        st.error(f"Worksheet '{worksheet_name}' not found in the spreadsheet.")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading data from Google Sheet: {e}")
        return pd.DataFrame()

def append_row_to_gsheet(sheet_url, row_data, worksheet_name=None):
    client = get_gspread_client()
    if not client:
        return False, "Google Sheets client not initialized."
    try:
        spreadsheet = client.open_by_url(sheet_url)
        if worksheet_name:
            worksheet = spreadsheet.worksheet(worksheet_name)
        else:
            worksheet = spreadsheet.get_worksheet(0)
        
        worksheet.append_row(row_data)
        return True, "Row appended successfully."
    except Exception as e:
        return False, f"Error appending row to Google Sheet: {e}"

def update_row_in_gsheet(sheet_url, row_index, row_data, worksheet_name=None):
    client = get_gspread_client()
    if not client:
        return False, "Google Sheets client not initialized."
    try:
        spreadsheet = client.open_by_url(sheet_url)
        if worksheet_name:
            worksheet = spreadsheet.worksheet(worksheet_name)
        else:
            worksheet = spreadsheet.get_worksheet(0)
        
        # gspread row_index is 1-based
        worksheet.update(f'A{row_index+1}', [row_data])
        return True, "Row updated successfully."
    except Exception as e:
        return False, f"Error updating row in Google Sheet: {e}"

# --- AUTHENTICATION --- 
def check_password():
    """Returns `True` if the user enters the correct password."""

    def password_entered():
        """Checks whether a password entered by the user is correct."""
        if st.session_state["username"] in DEMO_ACCOUNTS and \
           DEMO_ACCOUNTS[st.session_state["username"]]["password"] == st.session_state["password"]:
            st.session_state["password_correct"] = True
            st.session_state["user_info"] = DEMO_ACCOUNTS[st.session_state["username"]]
            del st.session_state["password"]
            del st.session_state["username"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # First run, show inputs for username + password.
        st.text_input("Username", on_change=password_entered, key="username")
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        # Password not correct, show input + error.
        st.text_input("Username", on_change=password_entered, key="username")
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("😕 User not known or password incorrect")
        return False
    else:
        # Password correct.
        return True

# --- MAIN APP --- 

# Initialize Vapi client in session state
if 'vapi_phone_system' not in st.session_state:
    # VAPI_API_KEY should be in Streamlit secrets or environment variables
    vapi_api_key = os.getenv("VAPI_API_KEY")
    if not vapi_api_key:
        try:
            vapi_api_key = st.secrets.get("VAPI_API_KEY")
        except:
            vapi_api_key = None
    
    if vapi_api_key:
        st.session_state.vapi_phone_system = AudioFixedAIPhoneSystem(api_key=vapi_api_key)
        success, msg = st.session_state.vapi_phone_system.initialize_system()
        if not success:
            st.error(f"Vapi system initialization failed: {msg}")
    else:
        st.session_state.vapi_phone_system = None

if check_password():
    st.sidebar.title(f"Welcome, {st.session_state['user_info']['name']}!")
    st.sidebar.write(f"Role: {st.session_state['user_info']['role']}")
    st.sidebar.write(f"Team: {st.session_state['user_info']['team']}")

    # Sidebar Navigation
    st.sidebar.header("Navigation")
    page = st.sidebar.radio("Go to", [
        "Dashboard", 
        "Customer Management", 
        "Invoice Management", 
        "AI Phone System", 
        "Team Management",
        "Price List",
        "Calendar View",
        "Settings"
    ])

    # VAPI API Integration Sidebar
    st.sidebar.markdown("---")
    st.sidebar.header("🤖 AI Agents")
    
    if st.session_state.vapi_phone_system:
        # Quick Agent Access
        st.sidebar.subheader("Quick Call")
        agent_names = list(AI_ASSISTANTS.keys())
        selected_sidebar_agent = st.sidebar.selectbox("Select Agent", agent_names, key="sidebar_agent")
        
        # Display agent info
        if selected_sidebar_agent:
            agent_info = AI_ASSISTANTS[selected_sidebar_agent]
            st.sidebar.write(f"**{agent_info['name']}**")
            st.sidebar.write(f"Category: {agent_info['category']}")
            st.sidebar.write(f"Availability: {agent_info['availability']}")
            
            # Quick actions
            col1, col2 = st.sidebar.columns(2)
            with col1:
                if st.button("📞 Call", key="sidebar_call"):
                    phone_number = st.sidebar.text_input("Phone #", key="sidebar_phone")
                    if phone_number:
                        success, msg = st.session_state.vapi_phone_system.start_outbound_call(
                            phone_number, selected_sidebar_agent, user_info=st.session_state['user_info']
                        )
                        if success:
                            st.sidebar.success("Call started!")
                        else:
                            st.sidebar.error(msg)
            
            with col2:
                if st.button("🔗 Link", key="sidebar_link"):
                    success, msg, link = st.session_state.vapi_phone_system.create_server_call_link(
                        selected_sidebar_agent, user_info=st.session_state['user_info']
                    )
                    if success:
                        st.sidebar.success("Link created!")
                        st.sidebar.markdown(f"[Call Link]({link})")
                    else:
                        st.sidebar.error(msg)
        
        # Active calls indicator
        active_calls = [call for call in st.session_state.vapi_phone_system.get_all_calls() 
                       if call['status'] == 'active' or call['status'] == 'link_created']
        if active_calls:
            st.sidebar.markdown("---")
            st.sidebar.subheader("🟢 Active Calls")
            for call in active_calls[:3]:  # Show max 3 active calls
                st.sidebar.write(f"• {call['assistant_name']}")
                st.sidebar.write(f"  Status: {call['status']}")
    else:
        st.sidebar.warning("VAPI not configured")

    if page == "Dashboard":
        st.title("📊 Dashboard")
        st.write("Overview of key metrics and recent activities.")

        # Example data for analytics
        demo_data = [
            {"item": "Wash & Fold", "amount": 25.50, "date": "2024-01-05"},
            {"item": "Dry Cleaning", "amount": 45.00, "date": "2024-01-06"},
            {"item": "Ironing Service", "amount": 15.75, "date": "2024-01-05"},
            {"item": "Wash & Fold", "amount": 30.00, "date": "2024-01-07"},
            {"item": "Alterations", "amount": 55.00, "date": "2024-01-08"},
        ]

        st.header("Sales Analytics")
        analytics = calculate_analytics_with_numpy(demo_data)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Sales", f"${analytics.get('total', 0):.2f}")
        with col2:
            st.metric("Average Sale", f"${analytics.get('mean', 0):.2f}")
        with col3:
            st.metric("Median Sale", f"${analytics.get('median', 0):.2f}")

        df_processed = process_dataframe_with_pandas(demo_data)
        if not df_processed.empty:
            st.subheader("Sales by Category")
            category_sales = df_processed.groupby('amount_category')['amount'].sum().reset_index()
            fig_category = px.bar(category_sales, x='amount_category', y='amount', title='Sales by Amount Category')
            st.plotly_chart(fig_category)

            st.subheader("Sales Over Time")
            sales_over_time = df_processed.groupby('date')['amount'].sum().reset_index()
            fig_time = px.line(sales_over_time, x='date', y='amount', title='Daily Sales Trend')
            st.plotly_chart(fig_time)

    elif page == "Customer Management":
        st.title("👥 Customer Management")
        st.write("Manage customer details and interactions.")

        st.subheader("Customer List")
        customers_df = load_data_from_gsheet(DEFAULT_CUSTOMERS_SHEET)
        if not customers_df.empty:
            gb = GridOptionsBuilder.from_dataframe(customers_df)
            gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=10)
            gb.configure_columns(customers_df.columns, editable=True)
            gb.configure_selection('single', use_checkbox=True)
            gridOptions = gb.build()

            grid_response = AgGrid(
                customers_df,
                gridOptions=gridOptions,
                data_return_mode='AS_INPUT',
                update_mode='MODEL_CHANGED',
                fit_columns_on_grid_load=True,
                allow_unsafe_jscode=True, # Set it to True to allow jsfunction to be injected
                enable_enterprise_modules=True,
                height=350,
                width='100%',
                reload_data=True
            )

            selected_rows = grid_response['selected_rows']
            if selected_rows:
                st.subheader("Selected Customer Details")
                st.write(selected_rows[0])

                if st.button("Generate Customer PDF Report"):
                    customer_html = f"""
                    <h2>Customer: {selected_rows[0].get('Name', 'N/A')}</h2>
                    <p>Email: {selected_rows[0].get('Email', 'N/A')}</p>
                    <p>Phone: {selected_rows[0].get('Phone', 'N/A')}</p>
                    <p>Address: {selected_rows[0].get('Address', 'N/A')}</p>
                    """
                    pdf_file = generate_pdf_report_with_weasyprint(customer_html, "customer_report")
                    if os.path.exists(pdf_file):
                        with open(pdf_file, "rb") as f:
                            st.download_button(
                                label="Download PDF",
                                data=f.read(),
                                file_name="customer_report.pdf",
                                mime="application/pdf"
                            )
                    else:
                        st.error(pdf_file) # Display error message if PDF generation failed

        st.subheader("Add New Customer")
        with st.form("new_customer_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_customer_name = st.text_input("Name")
                new_customer_email = st.text_input("Email")
            with col2:
                new_customer_phone = st.text_input("Phone")
                new_customer_address = st.text_input("Address")
            submitted = st.form_submit_button("Add Customer")
            if submitted:
                if new_customer_name and new_customer_email:
                    row_data = [new_customer_name, new_customer_email, new_customer_phone, new_customer_address, datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
                    success, msg = append_row_to_gsheet(DEFAULT_CUSTOMERS_SHEET, row_data)
                    if success:
                        st.success(msg)
                        st.cache_data.clear() # Clear cache to reload data
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    st.error("Name and Email are required.")

    elif page == "Invoice Management":
        st.title("🧾 Invoice Management")
        st.write("Create, view, and manage invoices.")

        st.subheader("Invoice List")
        invoices_df = load_data_from_gsheet(HARDCODED_INVOICES_SHEET)
        if not invoices_df.empty:
            st.dataframe(invoices_df)
        else:
            st.info("No invoices found.")

        st.subheader("Create New Invoice")
        with st.form("new_invoice_form"):
            col1, col2 = st.columns(2)
            with col1:
                invoice_customer_name = st.text_input("Customer Name")
                invoice_amount = st.number_input("Amount", min_value=0.0, format="%.2f")
            with col2:
                invoice_date = st.date_input("Invoice Date")
                invoice_description = st.text_area("Description")
            submitted = st.form_submit_button("Generate Invoice")
            if submitted:
                if invoice_customer_name and invoice_amount:
                    row_data = [invoice_customer_name, invoice_amount, invoice_date.strftime("%Y-%m-%d"), invoice_description, datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
                    success, msg = append_row_to_gsheet(HARDCODED_INVOICES_SHEET, row_data)
                    if success:
                        st.success(msg)
                        st.cache_data.clear() # Clear cache to reload data
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    st.error("Customer Name and Amount are required.")

    elif page == "AI Phone System":
        st.title("📞 AI Phone System")
        st.write("Manage AI-powered phone calls and interactions.")

        if st.session_state.vapi_phone_system:
            phone_system = st.session_state.vapi_phone_system

            st.subheader("Start New Call")
            call_type = st.radio("Select Call Type", ["Outbound Call", "Server Call Link"], horizontal=True)

            assistant_options = list(AI_ASSISTANTS.keys())
            selected_assistant = st.selectbox("Select AI Assistant", assistant_options)

            if call_type == "Outbound Call":
                phone_number = st.text_input("Phone Number (e.g., +1234567890)")
                if st.button("Start Outbound Call"):
                    if phone_number:
                        success, msg = phone_system.start_outbound_call(phone_number, selected_assistant,
                                                                        user_info=st.session_state['user_info'])
                        if success:
                            st.success(msg)
                        else:
                            st.error(msg)
                    else:
                        st.error("Please enter a phone number.")
            elif call_type == "Server Call Link":
                if st.button("Generate Server Call Link"):
                    success, msg, link = phone_system.create_server_call_link(selected_assistant,
                                                                            user_info=st.session_state['user_info'])
                    if success:
                        st.success(msg)
                        st.markdown(f"Share this link: [Call Link]({link})")
                    else:
                        st.error(msg)

            st.subheader("Active Calls")
            active_calls = [call for call in phone_system.get_all_calls() if call['status'] == 'active' or call['status'] == 'link_created']
            if active_calls:
                active_calls_df = pd.DataFrame(active_calls)
                st.dataframe(active_calls_df)

                call_to_end = st.selectbox("Select Call ID to End", [call['call_id'] for call in active_calls])
                if st.button("End Selected Call"):
                    success, msg = phone_system.end_call(call_to_end)
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            else:
                st.info("No active calls.")

            st.subheader("Call Analytics")
            analytics = phone_system.get_call_analytics()
            st.json(analytics)

            st.subheader("Call Logs")
            for log in phone_system.get_call_logs():
                st.code(log)
        else:
            st.warning("Vapi API key is not configured. Please add VAPI_API_KEY to your Streamlit secrets.")

    elif page == "Calendar View":
        st.title("📅 Live Calendar View")
        st.write("Manage appointments, events, and scheduling.")

        # Calendar view options
        calendar_view = st.radio("Calendar View", ["Month View", "Week View", "Day View", "Agenda"], horizontal=True)
        
        # Sample calendar data - in a real app, this would come from a database
        if 'calendar_events' not in st.session_state:
            st.session_state.calendar_events = [
                {
                    "id": 1,
                    "title": "Customer Consultation - John Doe",
                    "date": datetime.now().date(),
                    "time": "10:00 AM",
                    "duration": "30 min",
                    "type": "Consultation",
                    "agent": "Agent Social",
                    "status": "Confirmed"
                },
                {
                    "id": 2,
                    "title": "Laundry Pickup - Jane Smith",
                    "date": datetime.now().date() + timedelta(days=1),
                    "time": "2:00 PM",
                    "duration": "15 min",
                    "type": "Pickup",
                    "agent": "Customer Support",
                    "status": "Pending"
                },
                {
                    "id": 3,
                    "title": "Team Meeting",
                    "date": datetime.now().date() + timedelta(days=2),
                    "time": "9:00 AM",
                    "duration": "60 min",
                    "type": "Meeting",
                    "agent": "Team",
                    "status": "Confirmed"
                }
            ]

        if calendar_view == "Month View":
            st.subheader("📅 Month View")
            
            # Create a simple month calendar using plotly
            current_date = datetime.now()
            month_start = current_date.replace(day=1)
            
            # Get events for the current month
            month_events = [event for event in st.session_state.calendar_events 
                           if event['date'].month == current_date.month and event['date'].year == current_date.year]
            
            # Display month calendar
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.write(f"### {current_date.strftime('%B %Y')}")
            
            # Create a simple calendar grid
            days_in_month = (month_start.replace(month=month_start.month % 12 + 1, day=1) - timedelta(days=1)).day
            start_weekday = month_start.weekday()
            
            # Calendar header
            weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            cols = st.columns(7)
            for i, day in enumerate(weekdays):
                cols[i].write(f"**{day}**")
            
            # Calendar body
            week_cols = st.columns(7)
            day_counter = 1
            
            # Empty cells for days before month starts
            for i in range(start_weekday):
                week_cols[i].write("")
            
            # Days of the month
            for day in range(1, days_in_month + 1):
                col_index = (start_weekday + day - 1) % 7
                
                # Check if there are events on this day
                day_date = current_date.replace(day=day).date()
                day_events = [e for e in month_events if e['date'] == day_date]
                
                if day_events:
                    week_cols[col_index].markdown(f"**{day}** 🔴")
                    for event in day_events:
                        week_cols[col_index].write(f"• {event['time']}")
                else:
                    week_cols[col_index].write(str(day))
                
                # Start new week
                if col_index == 6:
                    week_cols = st.columns(7)

        elif calendar_view == "Week View":
            st.subheader("📅 Week View")
            
            # Week navigation
            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                if st.button("← Previous Week"):
                    pass  # Implement week navigation
            with col2:
                current_week = datetime.now().strftime("Week of %B %d, %Y")
                st.write(f"### {current_week}")
            with col3:
                if st.button("Next Week →"):
                    pass  # Implement week navigation
            
            # Week view grid
            week_start = datetime.now().date() - timedelta(days=datetime.now().weekday())
            
            for i in range(7):
                day_date = week_start + timedelta(days=i)
                day_name = day_date.strftime("%A, %B %d")
                
                with st.expander(f"{day_name}", expanded=True):
                    day_events = [e for e in st.session_state.calendar_events if e['date'] == day_date]
                    
                    if day_events:
                        for event in day_events:
                            col1, col2, col3 = st.columns([2, 2, 1])
                            with col1:
                                st.write(f"**{event['time']}** - {event['title']}")
                            with col2:
                                st.write(f"Agent: {event['agent']}")
                            with col3:
                                status_color = "🟢" if event['status'] == 'Confirmed' else "🟡"
                                st.write(f"{status_color} {event['status']}")
                    else:
                        st.write("No events scheduled")

        elif calendar_view == "Day View":
            st.subheader("📅 Day View")
            
            # Day navigation
            selected_date = st.date_input("Select Date", datetime.now().date())
            
            # Time slots
            day_events = [e for e in st.session_state.calendar_events if e['date'] == selected_date]
            
            st.write(f"### {selected_date.strftime('%A, %B %d, %Y')}")
            
            # Create hourly time slots
            for hour in range(8, 18):  # 8 AM to 6 PM
                time_slot = f"{hour:02d}:00"
                
                # Check for events in this hour
                slot_events = [e for e in day_events if e['time'].startswith(f"{hour:02d}:") or e['time'].startswith(f"{hour}:")]
                
                with st.container():
                    col1, col2 = st.columns([1, 4])
                    with col1:
                        st.write(f"**{time_slot}**")
                    with col2:
                        if slot_events:
                            for event in slot_events:
                                st.info(f"📅 {event['title']} ({event['duration']}) - {event['agent']}")
                        else:
                            st.write("Available")

        elif calendar_view == "Agenda":
            st.subheader("📋 Agenda View")
            
            # Filter options
            col1, col2, col3 = st.columns(3)
            with col1:
                date_filter = st.selectbox("Time Range", ["Today", "This Week", "This Month", "All"])
            with col2:
                agent_filter = st.selectbox("Agent Filter", ["All Agents"] + list(AI_ASSISTANTS.keys()))
            with col3:
                status_filter = st.selectbox("Status Filter", ["All Status", "Confirmed", "Pending", "Cancelled"])
            
            # Apply filters
            filtered_events = st.session_state.calendar_events.copy()
            
            if date_filter == "Today":
                filtered_events = [e for e in filtered_events if e['date'] == datetime.now().date()]
            elif date_filter == "This Week":
                week_start = datetime.now().date() - timedelta(days=datetime.now().weekday())
                week_end = week_start + timedelta(days=6)
                filtered_events = [e for e in filtered_events if week_start <= e['date'] <= week_end]
            elif date_filter == "This Month":
                current_month = datetime.now().month
                current_year = datetime.now().year
                filtered_events = [e for e in filtered_events if e['date'].month == current_month and e['date'].year == current_year]
            
            if agent_filter != "All Agents":
                filtered_events = [e for e in filtered_events if e['agent'] == agent_filter]
            
            if status_filter != "All Status":
                filtered_events = [e for e in filtered_events if e['status'] == status_filter]
            
            # Display filtered events
            if filtered_events:
                events_df = pd.DataFrame(filtered_events)
                events_df['date'] = events_df['date'].astype(str)
                
                gb = GridOptionsBuilder.from_dataframe(events_df)
                gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=10)
                gb.configure_selection('single', use_checkbox=True)
                gridOptions = gb.build()

                grid_response = AgGrid(
                    events_df,
                    gridOptions=gridOptions,
                    data_return_mode='AS_INPUT',
                    update_mode='MODEL_CHANGED',
                    fit_columns_on_grid_load=True,
                    height=400,
                    width='100%'
                )
            else:
                st.info("No events match the selected filters.")

        # Add new event section
        st.markdown("---")
        st.subheader("➕ Add New Event")
        
        with st.form("new_event_form"):
            col1, col2 = st.columns(2)
            with col1:
                event_title = st.text_input("Event Title")
                event_date = st.date_input("Date")
                event_time = st.time_input("Time")
            with col2:
                event_duration = st.selectbox("Duration", ["15 min", "30 min", "45 min", "60 min", "90 min", "120 min"])
                event_type = st.selectbox("Event Type", ["Consultation", "Pickup", "Delivery", "Meeting", "Call", "Other"])
                event_agent = st.selectbox("Assign Agent", list(AI_ASSISTANTS.keys()))
            
            event_description = st.text_area("Description (Optional)")
            
            submitted = st.form_submit_button("Add Event")
            if submitted:
                if event_title and event_date:
                    new_event = {
                        "id": len(st.session_state.calendar_events) + 1,
                        "title": event_title,
                        "date": event_date,
                        "time": event_time.strftime("%I:%M %p"),
                        "duration": event_duration,
                        "type": event_type,
                        "agent": event_agent,
                        "status": "Confirmed",
                        "description": event_description
                    }
                    st.session_state.calendar_events.append(new_event)
                    st.success("Event added successfully!")
                    st.rerun()
                else:
                    st.error("Title and Date are required.")

        # Quick stats
        st.markdown("---")
        st.subheader("📊 Calendar Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_events = len(st.session_state.calendar_events)
            st.metric("Total Events", total_events)
        with col2:
            today_events = len([e for e in st.session_state.calendar_events if e['date'] == datetime.now().date()])
            st.metric("Today's Events", today_events)
        with col3:
            confirmed_events = len([e for e in st.session_state.calendar_events if e['status'] == 'Confirmed'])
            st.metric("Confirmed", confirmed_events)
        with col4:
            pending_events = len([e for e in st.session_state.calendar_events if e['status'] == 'Pending'])
            st.metric("Pending", pending_events)

    elif page == "Team Management":
        st.title("ဖွဲ့ Team Management")
        st.write("Manage teams and team members.")

        team_names = list(TEAM_STRUCTURE.keys())
        selected_team = st.selectbox("Select a Team", team_names)

        if selected_team:
            team_info = TEAM_STRUCTURE[selected_team]
            st.subheader(f"Details for {selected_team}")
            st.write(f"Team Lead: {team_info['team_lead']}")

            st.subheader("Team Members")
            members_df = pd.DataFrame(team_info['members'])
            st.dataframe(members_df)

    elif page == "Price List":
        st.title("💰 Price List")
        st.write("View and manage service pricing.")

        price_list_df = load_data_from_gsheet(PRICE_LIST_SHEET)
        if not price_list_df.empty:
            st.dataframe(price_list_df)
        else:
            st.info("No price list found.")

    elif page == "Settings":
        st.title("⚙️ Settings")
        st.write("Configure application settings.")

        st.subheader("External API Data Test")
        external_api_url = st.text_input("Enter API URL to test", "https://api.exchangerate-api.com/v4/latest/USD")
        if st.button("Fetch Data"):
            with st.spinner("Fetching data..."):
                data = fetch_external_data_with_requests(external_api_url)
                st.json(data)

        st.subheader("N8N Webhook Test")
        n8n_payload = st.text_area("Enter JSON payload for N8N webhook", "{\"event\": \"test\", \"data\": \"hello\"}")
        if st.button("Send to N8N"):
            try:
                payload_dict = json.loads(n8n_payload)
                response = requests.post(DEFAULT_N8N_WEBHOOK, json=payload_dict)
                st.write(f"Status Code: {response.status_code}")
                st.json(response.json())
            except json.JSONDecodeError:
                st.error("Invalid JSON payload.")
            except Exception as e:
                st.error(f"Error sending to N8N: {e}")

    # Always show the current time in the sidebar
    st.sidebar.markdown("---")
    st.sidebar.write(f"Current Time: {datetime.now().strftime('%H:%M:%S')}")

else:
    st.title("Login to 🧼 Lil J’s Ai Auto Laundry Pro")
    st.info("Enter your credentials to access the application.")


