#!/usr/bin/env python3
"""
Demo Verification Script
Quick check to ensure everything is ready for the AI-Ops demo
"""

import requests
import subprocess
import time
import sys

def check_port_forwards():
    """Check if all required port forwards are active"""
    print("🔍 Checking port forwards...")
    
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        lines = result.stdout.split('\n')
        
        port_forwards = []
        for line in lines:
            if 'kubectl port-forward' in line:
                port_forwards.append(line.strip())
        
        print(f"Found {len(port_forwards)} port forward processes")
        
        required_ports = ['3000', '9090', '3100', '8080']
        active_ports = []
        
        for port in required_ports:
            for line in port_forwards:
                if f':{port}->' in line:
                    active_ports.append(port)
                    break
        
        print(f"Active ports: {', '.join(active_ports)}")
        
        missing_ports = set(required_ports) - set(active_ports)
        if missing_ports:
            print(f"❌ Missing ports: {', '.join(missing_ports)}")
            return False
        else:
            print("✅ All required ports are active")
            return True
            
    except Exception as e:
        print(f"❌ Error checking port forwards: {e}")
        return False

def check_services():
    """Check if all services are accessible"""
    print("\n🔍 Checking service accessibility...")
    
    services = [
        ("Grafana", "http://localhost:3000/api/health"),
        ("Prometheus", "http://localhost:9090/api/v1/query?query=up"),
        ("Loki", "http://localhost:3100/loki/api/v1/labels"),
        ("Nginx", "http://localhost:8080")
    ]
    
    all_ok = True
    
    for name, url in services:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {name}: Accessible")
            else:
                print(f"❌ {name}: HTTP {response.status_code}")
                all_ok = False
        except Exception as e:
            print(f"❌ {name}: {e}")
            all_ok = False
    
    return all_ok

def check_python_scripts():
    """Check if Python scripts are ready"""
    print("\n🔍 Checking Python scripts...")
    
    scripts = [
        "ai-ops/utils/test_system.py",
        "ai-ops/monitoring/demo.py", 
        "ai-ops/core/log_anomaly.py",
        "ai-ops/core/metric_forecast.py",
        "ai-ops/utils/check_logs.py"
    ]
    
    all_ok = True
    
    for script in scripts:
        try:
            with open(script, 'r') as f:
                content = f.read()
                if len(content) > 100:  # Basic check for non-empty file
                    print(f"✅ {script}: Ready")
                else:
                    print(f"❌ {script}: Empty or too small")
                    all_ok = False
        except FileNotFoundError:
            print(f"❌ {script}: Not found")
            all_ok = False
        except Exception as e:
            print(f"❌ {script}: {e}")
            all_ok = False
    
    return all_ok

def check_kubernetes():
    """Check Kubernetes cluster status"""
    print("\n🔍 Checking Kubernetes cluster...")
    
    try:
        # Check pods
        result = subprocess.run(['kubectl', 'get', 'pods'], capture_output=True, text=True)
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            running_pods = [line for line in lines if 'Running' in line]
            print(f"✅ Kubernetes: {len(running_pods)} pods running")
            return True
        else:
            print(f"❌ Kubernetes: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Kubernetes: {e}")
        return False

def generate_demo_data():
    """Generate some demo data"""
    print("\n🔍 Generating demo data...")
    
    try:
        # Generate HTTP traffic
        for i in range(5):
            subprocess.run(['curl', '-s', 'http://localhost:8080'], capture_output=True)
            print(f"  Generated request {i+1}")
            time.sleep(0.5)
        
        print("✅ Demo data generated")
        return True
    except Exception as e:
        print(f"❌ Error generating demo data: {e}")
        return False

def main():
    """Main verification function"""
    print("🚀 AI-Ops Demo Verification")
    print("=" * 50)
    
    checks = [
        ("Port Forwards", check_port_forwards),
        ("Services", check_services),
        ("Python Scripts", check_python_scripts),
        ("Kubernetes", check_kubernetes),
        ("Demo Data", generate_demo_data)
    ]
    
    all_passed = True
    
    for check_name, check_func in checks:
        if not check_func():
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 DEMO READY! All checks passed.")
        print("\nYou can now run the demo following steps.md")
        print("\nQuick start:")
        print("1. python3 demo.py")
        print("2. Open http://localhost:3000 (admin/admin)")
        print("3. Follow the steps.md guide")
    else:
        print("❌ DEMO NOT READY! Some checks failed.")
        print("\nPlease fix the issues above before running the demo.")
        print("Check the troubleshooting section in steps.md")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
