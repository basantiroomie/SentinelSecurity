#!/usr/bin/env python3
"""
Comprehensive launcher for AI Insider Threat Detection System
Runs both backend and frontend in parallel
"""

import subprocess
import sys
import os
import signal
import time
from pathlib import Path

# ANSI color codes
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

class ServiceLauncher:
    def __init__(self):
        self.processes = []
        self.root_dir = Path(__file__).parent
        
    def print_banner(self):
        """Print startup banner"""
        print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}")
        print("  AI Insider Threat Detection System")
        print("  Starting Frontend & Backend Services")
        print(f"{'='*70}{Colors.ENDC}\n")
    
    def check_dependencies(self):
        """Check if required dependencies are installed"""
        print(f"{Colors.OKCYAN}Checking dependencies...{Colors.ENDC}")
        
        # Check Python dependencies
        try:
            import uvicorn
            print(f"{Colors.OKGREEN}✓ Backend dependencies found{Colors.ENDC}")
        except ImportError:
            print(f"{Colors.FAIL}✗ Backend dependencies missing. Run: pip install -r requirements.txt{Colors.ENDC}")
            return False
        
        # Check if frontend node_modules exists
        frontend_modules = self.root_dir / "frontend" / "node_modules"
        if not frontend_modules.exists():
            print(f"{Colors.WARNING}⚠ Frontend dependencies missing. Installing...{Colors.ENDC}")
            self.install_frontend_deps()
        else:
            print(f"{Colors.OKGREEN}✓ Frontend dependencies found{Colors.ENDC}")
        
        return True
    
    def install_frontend_deps(self):
        """Install frontend dependencies"""
        frontend_dir = self.root_dir / "frontend"
        try:
            subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
            print(f"{Colors.OKGREEN}✓ Frontend dependencies installed{Colors.ENDC}")
        except subprocess.CalledProcessError:
            print(f"{Colors.FAIL}✗ Failed to install frontend dependencies{Colors.ENDC}")
            sys.exit(1)
    
    def start_backend(self):
        """Start the backend server"""
        print(f"\n{Colors.OKBLUE}[BACKEND] Starting on http://localhost:8000{Colors.ENDC}")
        
        env = os.environ.copy()
        env['PYTHONUNBUFFERED'] = '1'
        
        process = subprocess.Popen(
            [sys.executable, "run.py"],
            cwd=self.root_dir,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        self.processes.append(('Backend', process))
        return process
    
    def start_frontend(self):
        """Start the frontend development server"""
        print(f"{Colors.OKBLUE}[FRONTEND] Starting on http://localhost:3000{Colors.ENDC}\n")
        
        frontend_dir = self.root_dir / "frontend"
        
        # Set environment to avoid browser auto-open
        env = os.environ.copy()
        env['BROWSER'] = 'none'
        
        process = subprocess.Popen(
            ["npm", "start"],
            cwd=frontend_dir,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        self.processes.append(('Frontend', process))
        return process
    
    def monitor_processes(self, backend_proc, frontend_proc):
        """Monitor both processes and handle their output"""
        print(f"{Colors.OKGREEN}{'='*70}")
        print("  Services are starting... Press Ctrl+C to stop all services")
        print(f"{'='*70}{Colors.ENDC}\n")
        
        try:
            while True:
                # Check backend output
                if backend_proc.poll() is None:
                    line = backend_proc.stdout.readline()
                    if line:
                        print(f"{Colors.OKBLUE}[BACKEND]{Colors.ENDC} {line.rstrip()}")
                else:
                    print(f"{Colors.FAIL}[BACKEND] Process exited{Colors.ENDC}")
                    break
                
                # Check frontend output
                if frontend_proc.poll() is None:
                    line = frontend_proc.stdout.readline()
                    if line:
                        print(f"{Colors.OKCYAN}[FRONTEND]{Colors.ENDC} {line.rstrip()}")
                else:
                    print(f"{Colors.FAIL}[FRONTEND] Process exited{Colors.ENDC}")
                    break
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print(f"\n{Colors.WARNING}Shutting down services...{Colors.ENDC}")
            self.cleanup()
    
    def cleanup(self):
        """Cleanup all running processes"""
        for name, process in self.processes:
            if process.poll() is None:
                print(f"{Colors.WARNING}Stopping {name}...{Colors.ENDC}")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
        
        print(f"{Colors.OKGREEN}All services stopped successfully{Colors.ENDC}\n")
        sys.exit(0)
    
    def run(self):
        """Main execution method"""
        self.print_banner()
        
        if not self.check_dependencies():
            sys.exit(1)
        
        # Start both services
        backend_proc = self.start_backend()
        time.sleep(2)  # Give backend a moment to start
        frontend_proc = self.start_frontend()
        
        # Monitor processes
        self.monitor_processes(backend_proc, frontend_proc)

def main():
    launcher = ServiceLauncher()
    
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        launcher.cleanup()
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    launcher.run()

if __name__ == "__main__":
    main()
