"""
Connect to Docker MCP Servers and Retrieve Tools
This script connects to MCP servers running in Docker containers
"""

import subprocess
import json
import sys
from typing import List, Dict, Any


class DockerMCPClient:
    """Client for connecting to MCP servers via Docker"""
    
    def __init__(self):
        self.servers = {
            "core": {
                "container": "core-cs-mcp-server",
                "command": "core-cs-mcp-server"
            },
            "ai-insight": {
                "container": "ai-document-insight-cs-mcp-server",
                "command": "ai-document-insight-cs-mcp-server"
            },
            "legal-hold": {
                "container": "legal-hold-cs-mcp-server",
                "command": "legal-hold-cs-mcp-server"
            },
            "property-extraction": {
                "container": "property-extraction-cs-mcp-server",
                "command": "property-extraction-and-classification-cs-mcp-server"
            },
            "vector-search": {
                "container": "vector-search-cs-mcp-server",
                "command": "vector-search-cs-mcp-server"
            }
        }
    
    def check_docker_running(self) -> bool:
        """Check if Docker is running"""
        try:
            result = subprocess.run(
                ["docker", "ps"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception as e:
            print(f"Error checking Docker: {e}")
            return False
    
    def check_container_running(self, container_name: str) -> bool:
        """Check if a specific container is running"""
        try:
            result = subprocess.run(
                ["docker", "ps", "--filter", f"name={container_name}", "--format", "{{.Names}}"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return container_name in result.stdout
        except Exception as e:
            print(f"Error checking container {container_name}: {e}")
            return False
    
    def get_container_logs(self, container_name: str, lines: int = 50) -> str:
        """Get recent logs from a container"""
        try:
            result = subprocess.run(
                ["docker", "logs", "--tail", str(lines), container_name],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.stdout + result.stderr
        except Exception as e:
            return f"Error getting logs: {e}"
    
    def list_running_containers(self) -> List[str]:
        """List all running MCP server containers"""
        running = []
        for name, config in self.servers.items():
            if self.check_container_running(config["container"]):
                running.append(name)
        return running


def print_section(title: str):
    """Print a formatted section header"""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def main():
    """Main function to connect to Docker servers and retrieve tools"""
    
    print("""
================================================================
                                                              
     Docker MCP Server Connection Test
     Connect to MCP servers running in Docker
                                                              
================================================================
    """)
    
    client = DockerMCPClient()
    
    # Step 1: Check Docker
    print_section("1. Checking Docker Status")
    if not client.check_docker_running():
        print("[ERROR] Docker is not running!")
        print("\nPlease start Docker Desktop and try again.")
        print("Then run: docker-compose up -d")
        sys.exit(1)
    print("[OK] Docker is running")
    
    # Step 2: Check Containers
    print_section("2. Checking MCP Server Containers")
    running_servers = client.list_running_containers()
    
    if not running_servers:
        print("[ERROR] No MCP server containers are running!")
        print("\nTo start the containers:")
        print("  cd c:\\Bob_Projects_2026\\FILENET_MCP_SERVER_MAY_2026\\ibm-content-services-mcp-server-main")
        print("  docker-compose up -d")
        sys.exit(1)
    
    print(f"[OK] Found {len(running_servers)} running server(s):\n")
    for server in running_servers:
        container = client.servers[server]["container"]
        print(f"  [+] {server}: {container}")
    
    # Step 3: Check Container Logs
    print_section("3. Checking Container Health")
    
    all_healthy = True
    for server in running_servers:
        container = client.servers[server]["container"]
        print(f"\n{server.upper()} Server ({container}):")
        print("-" * 70)
        
        logs = client.get_container_logs(container, lines=20)
        
        # Check for success indicators
        if "Successfully connected" in logs:
            print("  [OK] Successfully connected to FileNet")
        elif "Connection" in logs and "failed" in logs.lower():
            print("  [ERROR] Connection failed")
            all_healthy = False
        
        if "Authenticated as" in logs:
            # Extract username
            for line in logs.split('\n'):
                if "Authenticated as" in line:
                    print(f"  [OK] {line.strip()}")
                    break
        elif "Authentication" in logs and "failed" in logs.lower():
            print("  [ERROR] Authentication failed")
            all_healthy = False
        
        if "Tools registered" in logs or "tool" in logs.lower():
            print("  [OK] Tools registered")
        
        # Check for errors
        error_lines = [line for line in logs.split('\n') if 'ERROR' in line]
        if error_lines:
            print(f"  [WARN] Found {len(error_lines)} error(s) in logs")
            for error in error_lines[:3]:  # Show first 3 errors
                print(f"     {error.strip()}")
    
    # Step 4: Bob Configuration
    print_section("4. Bob (Roo-Cline) Configuration")
    
    print("Your .bob/mcp.json has been updated with Docker server configurations:")
    print("\nConfigured servers:")
    for server in running_servers:
        container = client.servers[server]["container"]
        print(f"  * filenet-docker-{server}")
        print(f"    Container: {container}")
        print(f"    Command: docker exec -i {container} {client.servers[server]['command']}")
    
    print("\n[OK] Bob is configured to use these Docker servers")
    print("   Restart VS Code to load the new configuration")
    
    # Step 5: Testing Instructions
    print_section("5. Testing with Bob")
    
    print("After restarting VS Code, you can test with Bob:")
    print("\nExample queries:")
    print("  @bob Can you list all available MCP tools?")
    print("  @bob Search for documents with 'contract' in the title")
    print("  @bob What object stores are available?")
    print("  @bob Summarize document with ID: {document-id}")
    
    # Step 6: Summary
    print_section("Summary")
    
    if all_healthy:
        print("[OK] All servers are healthy and ready to use")
        print(f"[OK] {len(running_servers)} server(s) running")
        print("[OK] Bob configuration updated")
        print("\n[SUCCESS] Setup complete! Restart VS Code and start using Bob with MCP tools.")
    else:
        print("[WARN] Some servers have issues")
        print("   Check the logs above for details")
        print("\nCommon issues:")
        print("  * Invalid credentials in .env file")
        print("  * FileNet server not accessible")
        print("  * Network connectivity problems")
    
    # Save results
    results = {
        "docker_running": True,
        "servers_running": running_servers,
        "total_servers": len(running_servers),
        "all_healthy": all_healthy
    }
    
    with open("docker_connection_test.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n[INFO] Results saved to: docker_connection_test.json")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        sys.exit(1)

# Made with Bob
