from fastapi import APIRouter, Depends, HTTPException, status, Body
from typing import Dict, Optional
from app.routes.auth import get_current_user
from app.models.user import User
import threading
import time
import random
import sqlite3
import os
from datetime import datetime

router = APIRouter()

# Simulation state
simulation_state = {
    "running": False,
    "thread": None,
    "total_events": 0,
    "threat_events": 0,
    "threat_percentage": 20,
}

# Simulation data
NORMAL_IPS = ["192.168.1.100", "127.0.0.1", "10.0.0.5", "172.16.0.10"]
SUSPICIOUS_IPS = ["203.0.113.5", "91.108.23.45", "185.176.43.101", "45.227.253.98"]
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15",
    "Mozilla/5.0 (Linux; Android 10; SM-G970U) AppleWebKit/537.36"
]
NORMAL_FILES = ["/documents/report.pdf", "/images/presentation.pptx", "/projects/code.zip"]
SENSITIVE_FILES = ["/hr/employee_database.xlsx", "/finance/annual_report.pdf", "/security/access_logs.csv"]
FILE_ACTIONS = ["VIEW", "DOWNLOAD", "UPLOAD", "DELETE", "MODIFY"]

IP_LOCATIONS = {
    "192.168.1.100": {"city": "New York", "country": "United States", "latitude": 40.7128, "longitude": -74.0060},
    "127.0.0.1": {"city": "Localhost", "country": "Internal", "latitude": 0, "longitude": 0},
    "10.0.0.5": {"city": "San Francisco", "country": "United States", "latitude": 37.7749, "longitude": -122.4194},
    "172.16.0.10": {"city": "Chicago", "country": "United States", "latitude": 41.8781, "longitude": -87.6298},
    "203.0.113.5": {"city": "Moscow", "country": "Russia", "latitude": 55.7558, "longitude": 37.6173},
    "91.108.23.45": {"city": "Beijing", "country": "China", "latitude": 39.9042, "longitude": 116.4074},
    "185.176.43.101": {"city": "Tehran", "country": "Iran", "latitude": 35.6892, "longitude": 51.3890},
    "45.227.253.98": {"city": "Lagos", "country": "Nigeria", "latitude": 6.5244, "longitude": 3.3792}
}

VALID_USERS = ["admin@example.com", "user1@example.com", "user2@example.com"]


def get_db_connection():
    """Get SQLite database connection"""
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "sentinel.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def get_user_id(email):
    """Get user ID from email"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    return result["id"] if result else None


def log_activity_direct(user_email, ip_address, success, user_agent, is_anomalous=False):
    """Log login activity directly to database"""
    try:
        user_id = get_user_id(user_email)
        if not user_id:
            return False
        
        location = IP_LOCATIONS.get(ip_address, {"city": "Unknown", "country": "Unknown", "latitude": 0, "longitude": 0})
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO login_activities 
            (user_id, ip_address, location, success, user_agent, anomaly_score, is_anomalous, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            ip_address,
            f"{location['city']}, {location['country']}",
            success,
            user_agent,
            0.8 if is_anomalous else 0.1,
            is_anomalous,
            datetime.utcnow()
        ))
        
        conn.commit()
        conn.close()
        
        simulation_state["total_events"] += 1
        if is_anomalous:
            simulation_state["threat_events"] += 1
        
        return True
    except Exception as e:
        print(f"Error logging activity: {str(e)}")
        return False


def log_file_activity_direct(user_email, file_path, action, is_suspicious=False):
    """Log file activity directly to database"""
    try:
        user_id = get_user_id(user_email)
        if not user_id:
            return False
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO file_activities 
            (user_id, file_path, action, file_size, is_sensitive, anomaly_score, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            file_path,
            action,
            random.randint(100, 10000),
            is_suspicious,
            0.75 if is_suspicious else 0.15,
            datetime.utcnow()
        ))
        
        conn.commit()
        conn.close()
        
        simulation_state["total_events"] += 1
        if is_suspicious:
            simulation_state["threat_events"] += 1
        
        return True
    except Exception as e:
        print(f"Error logging file activity: {str(e)}")
        return False


def simulate_event():
    """Simulate a single security event"""
    current_percentage = (simulation_state["threat_events"] / simulation_state["total_events"] * 100) if simulation_state["total_events"] > 0 else 0
    
    event_type = random.choices(
        ['normal_login', 'failed_login', 'suspicious_login', 'normal_file', 'suspicious_file'],
        weights=[40, 15, 10, 25, 10] if current_percentage >= simulation_state["threat_percentage"] else [30, 10, 15, 20, 25],
        k=1
    )[0]
    
    user_email = random.choice(VALID_USERS)
    
    if event_type == 'normal_login':
        log_activity_direct(user_email, random.choice(NORMAL_IPS), True, random.choice(USER_AGENTS), False)
    elif event_type == 'failed_login':
        log_activity_direct(user_email, random.choice(NORMAL_IPS), False, random.choice(USER_AGENTS), False)
    elif event_type == 'suspicious_login':
        log_activity_direct(user_email, random.choice(SUSPICIOUS_IPS), True, random.choice(USER_AGENTS), True)
    elif event_type == 'normal_file':
        log_file_activity_direct(user_email, random.choice(NORMAL_FILES), random.choice(FILE_ACTIONS), False)
    else:
        log_file_activity_direct(user_email, random.choice(SENSITIVE_FILES), random.choice(FILE_ACTIONS), True)


def simulation_worker():
    """Background thread worker for simulation"""
    print("🚀 Simulation started")
    while simulation_state["running"]:
        simulate_event()
        time.sleep(random.uniform(0.5, 2))
    print("🛑 Simulation stopped")


@router.post("/start")
async def start_simulation(current_user: User = Depends(get_current_user)):
    """Start the threat simulation"""
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    
    if simulation_state["running"]:
        return {"message": "Simulation is already running", "status": "running"}
    
    simulation_state["running"] = True
    thread = threading.Thread(target=simulation_worker, daemon=True)
    thread.start()
    simulation_state["thread"] = thread
    
    return {
        "message": "Simulation started successfully",
        "status": "running",
        "threat_percentage": simulation_state["threat_percentage"]
    }


@router.post("/stop")
async def stop_simulation(current_user: User = Depends(get_current_user)):
    """Stop the threat simulation"""
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    
    if not simulation_state["running"]:
        return {"message": "No simulation is running", "status": "stopped"}
    
    simulation_state["running"] = False
    time.sleep(1)  # Give thread time to finish
    
    return {
        "message": "Simulation stopped successfully",
        "status": "stopped",
        "total_events": simulation_state["total_events"],
        "threat_events": simulation_state["threat_events"]
    }


@router.get("/status")
async def get_simulation_status(current_user: User = Depends(get_current_user)):
    """Get current simulation status"""
    current_percentage = (simulation_state["threat_events"] / simulation_state["total_events"] * 100) if simulation_state["total_events"] > 0 else 0
    
    return {
        "running": simulation_state["running"],
        "total_events": simulation_state["total_events"],
        "threat_events": simulation_state["threat_events"],
        "current_threat_percentage": round(current_percentage, 2),
        "target_threat_percentage": simulation_state["threat_percentage"]
    }


@router.post("/reset")
async def reset_simulation(current_user: User = Depends(get_current_user)):
    """Reset simulation statistics"""
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    
    if simulation_state["running"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Stop simulation before resetting")
    
    simulation_state["total_events"] = 0
    simulation_state["threat_events"] = 0
    
    return {"message": "Simulation statistics reset", "total_events": 0, "threat_events": 0}


@router.put("/config")
async def update_simulation_config(
    threat_percentage: int = Body(..., embed=True),
    current_user: User = Depends(get_current_user)
):
    """Update simulation configuration"""
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    
    if threat_percentage < 0 or threat_percentage > 100:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Threat percentage must be between 0 and 100")
    
    simulation_state["threat_percentage"] = threat_percentage
    
    return {
        "message": "Configuration updated",
        "threat_percentage": simulation_state["threat_percentage"]
    }
