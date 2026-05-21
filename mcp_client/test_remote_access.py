"""
Test Remote Access to MCP HTTP Server
Verifies that the server is accessible from network
"""

import requests
import json
import sys
import socket


def get_local_ip():
    """Get local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "Unable to determine"


def test_remote_access():
    """Test remote access to MCP HTTP server"""
    
    print("\n" + "="*70)
    print("  MCP HTTP Server Remote Access Test")
    print("="*70 + "\n")
    
    local_ip = get_local_ip()
    print(f"Your Local IP: {local_ip}")
    print(f"Server Port: 8000\n")
    
    # Test endpoints
    endpoints = [
        ("localhost", "http://localhost:8000"),
        ("local IP", f"http://{local_ip}:8000")
    ]
    
    results = {}
    
    for name, base_url in endpoints:
        print(f"Testing {name} ({base_url})...")
        print("-" * 70)
        
        # Health check
        try:
            response = requests.get(f"{base_url}/health", timeout=5)
            if response.status_code == 200:
                print(f"  [OK] Health check: OK")
                results[name] = {"health": True}
            else:
                print(f"  [ERROR] Health check: Failed (status {response.status_code})")
                results[name] = {"health": False}
                continue
        except Exception as e:
            print(f"  [ERROR] Health check: Failed ({e})")
            results[name] = {"health": False}
            continue
        
        # List servers
        try:
            response = requests.get(f"{base_url}/servers", timeout=5)
            if response.status_code == 200:
                data = response.json()
                server_count = len(data.get('servers', []))
                print(f"  [OK] List servers: OK ({server_count} servers)")
                results[name]["servers"] = True
            else:
                print(f"  [ERROR] List servers: Failed")
                results[name]["servers"] = False
        except Exception as e:
            print(f"  [ERROR] List servers: Failed ({e})")
            results[name]["servers"] = False
        
        # List core tools
        try:
            response = requests.get(f"{base_url}/servers/core/tools", timeout=30)
            if response.status_code == 200:
                data = response.json()
                tool_count = data.get('tool_count', 0)
                print(f"  [OK] List core tools: OK ({tool_count} tools)")
                results[name]["tools"] = True
            else:
                print(f"  [ERROR] List core tools: Failed")
                results[name]["tools"] = False
        except Exception as e:
            print(f"  [ERROR] List core tools: Failed ({e})")
            results[name]["tools"] = False
        
        print()
    
    # Summary
    print("="*70)
    print("  Summary")
    print("="*70 + "\n")
    
    all_passed = all(
        result.get("health") and result.get("servers") and result.get("tools")
        for result in results.values()
    )
    
    if all_passed:
        print("[SUCCESS] All tests passed!")
        print("\nYour server is ready for remote access.")
        print("\nNext steps:")
        print("1. Configure firewall to allow port 8000")
        print("2. Copy remote_mcp_configs/bob_remote_config.json to remote computer")
        print("3. Update the IP address in the config file")
        print("4. Restart Bob/Claude on remote computer")
        print("\nRemote configuration:")
        print(f'  "http://{local_ip}:8000/servers/core"')
    else:
        print("[FAILED] Some tests failed")
        print("\nTroubleshooting:")
        if not results.get("localhost", {}).get("health"):
            print("  - Docker container may not be running")
            print("  - Run: docker ps --filter 'name=mcp-http-server'")
        if results.get("localhost", {}).get("health") and not results.get("local IP", {}).get("health"):
            print("  - Firewall may be blocking port 8000")
            print("  - Run as Admin: New-NetFirewallRule -DisplayName 'MCP HTTP Server' -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow")
    
    print()
    
    # Save results
    output = {
        "local_ip": local_ip,
        "port": 8000,
        "test_results": results,
        "all_passed": all_passed,
        "remote_url": f"http://{local_ip}:8000/servers/core"
    }
    
    with open("remote_access_test_results.json", "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"Results saved to: remote_access_test_results.json\n")
    
    return all_passed


if __name__ == "__main__":
    try:
        success = test_remote_access()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

# Made with Bob
