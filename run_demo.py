#!/usr/bin/env python3
"""
AI-Ops Demo Launcher
Easy way to run the AI-Ops demonstration with proper path handling.
"""

import sys
import os
import subprocess

def main():
    print("🤖 AI-Ops Demo Launcher")
    print("=" * 50)
    
    # Add current directory to Python path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    
    # Change to the correct directory
    os.chdir(current_dir)
    
    print("🚀 Starting AI-Ops demonstration...")
    print("📁 Working directory:", current_dir)
    print()
    
    try:
        # Run the demo
        demo_path = os.path.join("ai-ops", "monitoring", "demo.py")
        result = subprocess.run([sys.executable, demo_path], check=True)
        
        print("\n✅ Demo completed successfully!")
        print("\n📱 Check your Slack channel for AI-generated alerts!")
        print("🌐 Access Grafana at: http://localhost:3000 (admin/admin)")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Demo failed with exit code: {e.returncode}")
        return 1
    except FileNotFoundError:
        print("❌ Demo script not found. Please check the file structure.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
