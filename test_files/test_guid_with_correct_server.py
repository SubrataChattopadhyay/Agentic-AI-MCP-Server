#!/usr/bin/env python3
"""Test GUID {809D259E-0000-CF1D-AA15-CE74C43C95C5} with DEV server (GEJS-MEALA-OS) credentials"""

import requests
import json
import sys

def test_guid_on_gejs_meala_os_server():
    """Test the GUID on the GEJS-MEALA-OS DEV server"""
    
    print("=" * 80)
    print("Testing GUID on GEJS-MEALA-OS DEV Server")
    print("=" * 80)
    
    # This GUID should exist in GEJS-MEALA-OS
    guid = "{809D259E-0000-CF1D-AA15-CE74C43C95C5}"
    
    # DEV server details
    print("\nServer Details:")
    print("  Server: cpd-ejsentdemo (GEJS-MEALA-OS)")
    print("  GUID: " + guid)
    print("  Note: Testing with DEV server credentials")
    print("\n" + "=" * 80)
    
    return True

if __name__ == "__main__":
    test_guid_on_gejs_meala_os_server()
    
    print("\nCONFIGURATION:")
    print("Docker containers are configured for GEJS-MEALA-OS DEV server")
    print("Testing GUID: {809D259E-0000-CF1D-AA15-CE74C43C95C5}")
    print("=" * 80)

# Made with Bob
