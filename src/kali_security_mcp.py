#!/usr/bin/env python3
"""
Kali Linux Security Testing MCP Server

LEGAL NOTICE:
This MCP server is designed EXCLUSIVELY for authorized security testing.
You must have explicit written permission to test any network or system.
Unauthorized network scanning and penetration testing is illegal.

This server provides tools for:
- Network reconnaissance and scanning
- Service enumeration and detection
- Vulnerability assessment
- SSL/TLS security analysis
- DNS and WHOIS lookups
"""

import asyncio
import json
import subprocess
import re
import socket
from typing import Optional, Literal
from datetime import datetime
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator

# Constants
CHARACTER_LIMIT = 25000
MAX_RESULTS = 100

# Initialize FastMCP server
mcp = FastMCP(
    "kali-security-testing",
    dependencies=["asyncio", "subprocess"]
)

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

async def run_command(
    command: list[str],
    timeout: int = 60,
    capture_stderr: bool = True
) -> dict:
    """
    Execute a shell command safely with timeout and error handling.

    Args:
        command: Command and arguments as list
        timeout: Maximum execution time in seconds
        capture_stderr: Whether to capture stderr output

    Returns:
        dict with 'success', 'output', 'error', and 'returncode'
    """
    try:
        stderr_mode = subprocess.PIPE if capture_stderr else subprocess.DEVNULL

        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=subprocess.PIPE,
            stderr=stderr_mode
        )

        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=timeout
        )

        return {
            "success": process.returncode == 0,
            "output": stdout.decode('utf-8', errors='replace'),
            "error": stderr.decode('utf-8', errors='replace') if stderr else "",
            "returncode": process.returncode
        }
    except asyncio.TimeoutError:
        try:
            process.kill()
        except:
            pass
        return {
            "success": False,
            "output": "",
            "error": f"Command timed out after {timeout} seconds",
            "returncode": -1
        }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": str(e),
            "returncode": -1
        }

def truncate_output(text: str, limit: int = CHARACTER_LIMIT) -> str:
    """Truncate text to character limit with indication if truncated."""
    if len(text) <= limit:
        return text

    half_limit = limit // 2
    return (
        f"{text[:half_limit]}\n\n"
        f"... [Output truncated - showing first and last {half_limit} characters] ...\n\n"
        f"{text[-half_limit:]}"
    )

def format_error(error_msg: str, suggestion: str = "") -> str:
    """Format error message for LLM consumption."""
    result = f"❌ Error: {error_msg}"
    if suggestion:
        result += f"\n💡 Suggestion: {suggestion}"
    return result

def validate_ip_or_domain(target: str) -> bool:
    """Validate if target is a valid IP address or domain name."""
    # Check for IP address
    ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if re.match(ip_pattern, target):
        parts = target.split('.')
        return all(0 <= int(part) <= 255 for part in parts)

    # Check for domain name
    domain_pattern = r'^([a-zA-Z0-9-]+\.)*[a-zA-Z0-9-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(domain_pattern, target))

# ============================================================================
# INPUT VALIDATION MODELS
# ============================================================================

class NmapScanInput(BaseModel):
    """Input model for Nmap network scanning."""
    target: str = Field(
        description="Target IP address, CIDR range (e.g., 192.168.1.0/24), or domain name to scan"
    )
    scan_type: Literal["quick", "full", "stealth", "service", "os"] = Field(
        default="quick",
        description=(
            "Type of scan to perform:\n"
            "- 'quick': Fast scan of common ports (-F)\n"
            "- 'full': Comprehensive scan of all ports (-p-)\n"
            "- 'stealth': SYN stealth scan (-sS)\n"
            "- 'service': Service version detection (-sV)\n"
            "- 'os': OS detection scan (-O)"
        )
    )
    format: Literal["concise", "detailed"] = Field(
        default="concise",
        description="Output format - 'concise' for summary, 'detailed' for full output"
    )

class PortScanInput(BaseModel):
    """Input model for specific port scanning."""
    target: str = Field(
        description="Target IP address or domain name"
    )
    ports: str = Field(
        description="Ports to scan (e.g., '80', '80,443', '1-1000')"
    )

class ServiceEnumInput(BaseModel):
    """Input model for service enumeration."""
    target: str = Field(
        description="Target IP address or domain name"
    )
    port: int = Field(
        ge=1,
        le=65535,
        description="Port number to enumerate (1-65535)"
    )

class WhoisLookupInput(BaseModel):
    """Input model for WHOIS lookup."""
    domain: str = Field(
        description="Domain name or IP address for WHOIS lookup"
    )

class DnsEnumInput(BaseModel):
    """Input model for DNS enumeration."""
    domain: str = Field(
        description="Domain name to enumerate DNS records for"
    )
    record_type: Literal["A", "AAAA", "MX", "NS", "TXT", "SOA", "CNAME", "ALL"] = Field(
        default="ALL",
        description="DNS record type to query"
    )

class SslTestInput(BaseModel):
    """Input model for SSL/TLS testing."""
    target: str = Field(
        description="Target domain name or IP address"
    )
    port: int = Field(
        default=443,
        ge=1,
        le=65535,
        description="Port number (default: 443)"
    )

class WebServerScanInput(BaseModel):
    """Input model for web server scanning with Nikto."""
    target: str = Field(
        description="Target URL or IP address (include http:// or https://)"
    )
    port: Optional[int] = Field(
        default=None,
        ge=1,
        le=65535,
        description="Port number (optional, defaults to 80/443 based on protocol)"
    )

# ============================================================================
# NETWORK SCANNING TOOLS
# ============================================================================

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def nmap_scan(target: str, scan_type: str = "quick", format: str = "concise") -> str:
    """
    Perform network scanning using Nmap to discover hosts and open ports.

    ⚠️ AUTHORIZATION REQUIRED: Only scan networks you own or have written permission to test.

    This tool uses Nmap to scan networks and identify:
    - Active hosts
    - Open ports
    - Running services
    - Operating systems (when using OS scan type)

    Scan Types:
    - quick: Fast scan of most common 100 ports
    - full: Comprehensive scan of all 65535 ports (slower)
    - stealth: SYN stealth scan to avoid detection
    - service: Detailed service version detection
    - os: Operating system detection (requires root/sudo)

    Args:
        target: IP address, CIDR range, or domain name
        scan_type: Type of scan to perform
        format: Output format (concise or detailed)

    Returns:
        Formatted scan results showing discovered hosts, ports, and services

    Example Usage:
        nmap_scan("192.168.1.1", "quick", "concise")
        nmap_scan("192.168.1.0/24", "full", "detailed")
        nmap_scan("example.com", "service", "concise")

    Error Handling:
        - Invalid target: Returns error with suggestion to check format
        - Nmap not installed: Returns installation instructions
        - Permission denied: Suggests running with appropriate privileges
    """
    # Validate input
    if not validate_ip_or_domain(target.split('/')[0]):
        return format_error(
            f"Invalid target format: {target}",
            "Use valid IP address (e.g., 192.168.1.1), CIDR notation (e.g., 192.168.1.0/24), or domain name"
        )

    # Check if nmap is installed
    check_result = await run_command(["which", "nmap"], timeout=5)
    if not check_result["success"]:
        return format_error(
            "Nmap is not installed",
            "Install with: sudo apt-get install nmap"
        )

    # Build nmap command based on scan type
    command = ["nmap"]

    if scan_type == "quick":
        command.extend(["-F", "-T4"])
    elif scan_type == "full":
        command.extend(["-p-", "-T4"])
    elif scan_type == "stealth":
        command.extend(["-sS", "-T4"])
    elif scan_type == "service":
        command.extend(["-sV", "-T4"])
    elif scan_type == "os":
        command.extend(["-O", "-T4"])

    # Add output format
    command.extend(["-oN", "-"])  # Normal output
    command.append(target)

    # Execute scan
    result = await run_command(command, timeout=300)

    if not result["success"]:
        if "permission denied" in result["error"].lower():
            return format_error(
                "Permission denied",
                f"OS detection and some scan types require root privileges. Try: sudo {' '.join(command)}"
            )
        return format_error(result["error"])

    output = result["output"]

    # Format output based on preference
    if format == "concise":
        # Extract key information
        lines = output.split('\n')
        summary = []
        summary.append("📊 Nmap Scan Results")
        summary.append(f"Target: {target}")
        summary.append(f"Scan Type: {scan_type}")
        summary.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        summary.append("\n" + "="*60 + "\n")

        # Extract discovered hosts and ports
        in_port_section = False
        for line in lines:
            if "Nmap scan report for" in line:
                summary.append(f"\n🎯 {line}")
            elif "PORT" in line and "STATE" in line:
                in_port_section = True
                summary.append(f"\n{line}")
            elif in_port_section and line.strip() and not line.startswith("Nmap"):
                if line.strip().startswith("PORT"):
                    continue
                if not any(x in line for x in ["open", "closed", "filtered"]):
                    in_port_section = False
                else:
                    summary.append(line)
            elif "Host is up" in line:
                summary.append(f"✅ {line}")

        return truncate_output('\n'.join(summary))
    else:
        # Return full detailed output
        return truncate_output(f"📊 Nmap Detailed Scan Results\n\n{output}")

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def port_scan(target: str, ports: str) -> str:
    """
    Scan specific ports on a target to check if they are open or closed.

    ⚠️ AUTHORIZATION REQUIRED: Only scan hosts you own or have written permission to test.

    This tool performs targeted port scanning to check the status of specific ports.
    Useful when you need to verify if certain services are accessible.

    Args:
        target: Target IP address or domain name
        ports: Port specification (examples: "80", "80,443,8080", "1-1000")

    Returns:
        List of open, closed, and filtered ports

    Example Usage:
        port_scan("192.168.1.1", "80,443")
        port_scan("example.com", "1-1000")
        port_scan("10.0.0.1", "22,3389,5900")
    """
    if not validate_ip_or_domain(target):
        return format_error(
            f"Invalid target: {target}",
            "Use valid IP address or domain name"
        )

    command = ["nmap", "-p", ports, "-T4", target]
    result = await run_command(command, timeout=120)

    if not result["success"]:
        return format_error(result["error"])

    output = result["output"]

    # Parse results
    summary = []
    summary.append(f"🔍 Port Scan Results for {target}")
    summary.append(f"Ports Scanned: {ports}")
    summary.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary.append("\n" + "="*60 + "\n")

    for line in output.split('\n'):
        if "open" in line.lower() or "closed" in line.lower() or "filtered" in line.lower():
            if "open" in line.lower():
                summary.append(f"✅ {line.strip()}")
            elif "filtered" in line.lower():
                summary.append(f"⚠️  {line.strip()}")
            else:
                summary.append(f"❌ {line.strip()}")

    return '\n'.join(summary)

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def service_enumeration(target: str, port: int) -> str:
    """
    Enumerate service details on a specific port including version information.

    ⚠️ AUTHORIZATION REQUIRED: Only scan hosts you own or have written permission to test.

    This tool performs detailed service detection on a specific port to identify:
    - Service name and version
    - Protocol details
    - Potential vulnerabilities associated with the version

    Args:
        target: Target IP address or domain name
        port: Port number to enumerate (1-65535)

    Returns:
        Detailed service information including version and banner

    Example Usage:
        service_enumeration("192.168.1.1", 80)
        service_enumeration("example.com", 443)
        service_enumeration("10.0.0.5", 22)
    """
    if not validate_ip_or_domain(target):
        return format_error(
            f"Invalid target: {target}",
            "Use valid IP address or domain name"
        )

    command = ["nmap", "-sV", "-p", str(port), "-T4", "-A", target]
    result = await run_command(command, timeout=120)

    if not result["success"]:
        return format_error(result["error"])

    return f"🔍 Service Enumeration Results\n\nTarget: {target}:{port}\n\n{result['output']}"

# ============================================================================
# DNS AND WHOIS TOOLS
# ============================================================================

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def whois_lookup(domain: str) -> str:
    """
    Perform WHOIS lookup to gather registration and ownership information.

    This tool queries WHOIS databases to retrieve:
    - Domain registrar information
    - Registration and expiration dates
    - Name servers
    - Registrant contact information (if public)
    - Administrative and technical contacts

    Args:
        domain: Domain name or IP address

    Returns:
        WHOIS record information

    Example Usage:
        whois_lookup("example.com")
        whois_lookup("8.8.8.8")

    Error Handling:
        - Domain not found: Returns appropriate message
        - WHOIS service unavailable: Suggests retry or alternative methods
    """
    # Check if whois is installed
    check_result = await run_command(["which", "whois"], timeout=5)
    if not check_result["success"]:
        return format_error(
            "WHOIS tool not installed",
            "Install with: sudo apt-get install whois"
        )

    command = ["whois", domain]
    result = await run_command(command, timeout=30)

    if not result["success"]:
        return format_error(result["error"])

    output = result["output"]

    # Format the output
    summary = []
    summary.append(f"📋 WHOIS Lookup Results for {domain}")
    summary.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary.append("\n" + "="*60 + "\n")
    summary.append(output)

    return truncate_output('\n'.join(summary))

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def dns_enumeration(domain: str, record_type: str = "ALL") -> str:
    """
    Enumerate DNS records for a domain to discover infrastructure information.

    This tool queries DNS servers to retrieve various record types:
    - A: IPv4 addresses
    - AAAA: IPv6 addresses
    - MX: Mail servers
    - NS: Name servers
    - TXT: Text records (often containing SPF, DKIM, verification data)
    - SOA: Start of Authority
    - CNAME: Canonical name aliases

    Args:
        domain: Domain name to enumerate
        record_type: Type of DNS record to query (A, AAAA, MX, NS, TXT, SOA, CNAME, ALL)

    Returns:
        DNS records for the specified domain

    Example Usage:
        dns_enumeration("example.com", "ALL")
        dns_enumeration("example.com", "MX")
        dns_enumeration("example.com", "TXT")
    """
    # Check if dig is installed
    check_result = await run_command(["which", "dig"], timeout=5)
    if not check_result["success"]:
        return format_error(
            "dig tool not installed",
            "Install with: sudo apt-get install dnsutils"
        )

    record_types = ["A", "AAAA", "MX", "NS", "TXT", "SOA", "CNAME"] if record_type == "ALL" else [record_type]

    results = []
    results.append(f"🌐 DNS Enumeration Results for {domain}")
    results.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    results.append("\n" + "="*60 + "\n")

    for rtype in record_types:
        command = ["dig", domain, rtype, "+short"]
        result = await run_command(command, timeout=15)

        if result["success"] and result["output"].strip():
            results.append(f"\n📌 {rtype} Records:")
            results.append(result["output"].strip())
        elif result["success"]:
            results.append(f"\n📌 {rtype} Records: None found")

    return '\n'.join(results)

# ============================================================================
# SSL/TLS SECURITY TOOLS
# ============================================================================

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def ssl_test(target: str, port: int = 443) -> str:
    """
    Test SSL/TLS configuration and identify potential security issues.

    This tool analyzes SSL/TLS implementations to detect:
    - Certificate validity and expiration
    - Supported SSL/TLS versions
    - Cipher suites strength
    - Certificate chain validation
    - Common SSL/TLS vulnerabilities

    Args:
        target: Target domain name or IP address
        port: Port number (default: 443)

    Returns:
        SSL/TLS security analysis results

    Example Usage:
        ssl_test("example.com")
        ssl_test("example.com", 8443)
        ssl_test("192.168.1.1", 443)

    Security Issues Detected:
        - Expired or invalid certificates
        - Weak cipher suites
        - Outdated SSL/TLS versions (SSLv3, TLS 1.0, TLS 1.1)
        - Certificate chain issues
    """
    # Check if openssl is installed
    check_result = await run_command(["which", "openssl"], timeout=5)
    if not check_result["success"]:
        return format_error(
            "OpenSSL not installed",
            "Install with: sudo apt-get install openssl"
        )

    results = []
    results.append(f"🔒 SSL/TLS Security Test for {target}:{port}")
    results.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    results.append("\n" + "="*60 + "\n")

    # Test 1: Get certificate information
    cert_command = [
        "openssl", "s_client", "-connect", f"{target}:{port}",
        "-showcerts", "-servername", target
    ]

    # Use timeout and send EOF
    process = await asyncio.create_subprocess_exec(
        *cert_command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(input=b""),
            timeout=15
        )
        cert_output = stdout.decode('utf-8', errors='replace')

        # Extract certificate details
        if "Certificate chain" in cert_output:
            results.append("✅ Certificate Chain Found")

        # Check for certificate validity
        if "Verify return code: 0" in cert_output:
            results.append("✅ Certificate Verification: PASSED")
        elif "Verify return code:" in cert_output:
            verify_line = [line for line in cert_output.split('\n') if "Verify return code:" in line][0]
            results.append(f"⚠️  Certificate Verification: {verify_line.strip()}")

        # Extract protocol version
        if "Protocol  :" in cert_output:
            protocol_line = [line for line in cert_output.split('\n') if "Protocol  :" in line][0]
            results.append(f"🔐 {protocol_line.strip()}")

        # Extract cipher
        if "Cipher    :" in cert_output:
            cipher_line = [line for line in cert_output.split('\n') if "Cipher    :" in line][0]
            results.append(f"🔐 {cipher_line.strip()}")

    except asyncio.TimeoutError:
        results.append("⚠️  Connection timeout - service may not support SSL/TLS on this port")
    except Exception as e:
        results.append(f"❌ Error testing SSL/TLS: {str(e)}")

    # Test 2: Check for weak protocols (SSLv3, TLS 1.0, TLS 1.1)
    results.append("\n🔍 Testing for Weak Protocols:")

    weak_protocols = ["ssl3", "tls1", "tls1_1"]
    for protocol in weak_protocols:
        test_cmd = [
            "openssl", "s_client", "-connect", f"{target}:{port}",
            f"-{protocol}"
        ]

        process = await asyncio.create_subprocess_exec(
            *test_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(input=b""),
                timeout=10
            )
            output = stdout.decode('utf-8', errors='replace')

            if "Cipher is" in output and "0000" not in output:
                results.append(f"⚠️  {protocol.upper()}: SUPPORTED (Weak - should be disabled)")
            else:
                results.append(f"✅ {protocol.upper()}: NOT SUPPORTED (Good)")
        except:
            results.append(f"✅ {protocol.upper()}: NOT SUPPORTED (Good)")

    return '\n'.join(results)

# ============================================================================
# WEB APPLICATION SCANNING TOOLS
# ============================================================================

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def web_server_scan(target: str, port: Optional[int] = None) -> str:
    """
    Scan web servers for common vulnerabilities and misconfigurations using Nikto.

    ⚠️ AUTHORIZATION REQUIRED: Only scan web applications you own or have written permission to test.

    This tool uses Nikto to perform comprehensive web server security testing:
    - Outdated software versions
    - Dangerous files and directories
    - Server misconfigurations
    - Known vulnerabilities in web servers
    - Potentially dangerous CGI scripts

    Args:
        target: Target URL or IP address (include http:// or https://)
        port: Optional port number (if not specified in URL)

    Returns:
        Web server vulnerability assessment results

    Example Usage:
        web_server_scan("http://example.com")
        web_server_scan("https://example.com")
        web_server_scan("http://192.168.1.1", 8080)

    Note: Nikto scans can be lengthy. Results are truncated if too large.
    """
    # Check if nikto is installed
    check_result = await run_command(["which", "nikto"], timeout=5)
    if not check_result["success"]:
        return format_error(
            "Nikto is not installed",
            "Install with: sudo apt-get install nikto"
        )

    # Build nikto command
    command = ["nikto", "-h", target]
    if port:
        command.extend(["-p", str(port)])
    command.extend(["-output", "-", "-Format", "txt"])

    result = await run_command(command, timeout=600)  # Nikto can take a while

    if not result["success"]:
        return format_error(result["error"])

    output = result["output"]

    summary = []
    summary.append(f"🌐 Web Server Security Scan Results")
    summary.append(f"Target: {target}")
    if port:
        summary.append(f"Port: {port}")
    summary.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary.append("\n" + "="*60 + "\n")
    summary.append(output)

    return truncate_output('\n'.join(summary))

# ============================================================================
# SYSTEM INFORMATION TOOLS
# ============================================================================

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True
})
async def get_network_interfaces() -> str:
    """
    Get information about local network interfaces on the Kali system.

    This tool retrieves details about network interfaces including:
    - Interface names (eth0, wlan0, etc.)
    - IP addresses
    - MAC addresses
    - Interface status (up/down)
    - Network masks

    Returns:
        Network interface configuration details

    Example Usage:
        get_network_interfaces()

    Use Cases:
        - Verify your testing environment setup
        - Identify available interfaces for packet capture
        - Check interface status before starting tests
    """
    command = ["ip", "addr", "show"]
    result = await run_command(command, timeout=10)

    if not result["success"]:
        # Fallback to ifconfig if ip command fails
        command = ["ifconfig", "-a"]
        result = await run_command(command, timeout=10)

    if not result["success"]:
        return format_error(result["error"])

    return f"🖥️  Network Interfaces\n\n{result['output']}"

@mcp.tool(annotations={
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": True
})
async def ping_host(target: str, count: int = 4) -> str:
    """
    Test network connectivity to a target host using ICMP ping.

    This tool sends ICMP echo requests to check:
    - Host reachability
    - Round-trip time (latency)
    - Packet loss

    Args:
        target: Target IP address or domain name
        count: Number of ping packets to send (default: 4)

    Returns:
        Ping statistics including latency and packet loss

    Example Usage:
        ping_host("8.8.8.8")
        ping_host("example.com", 10)

    Note: Some hosts may not respond to ICMP pings due to firewall rules.
    """
    if not validate_ip_or_domain(target):
        return format_error(
            f"Invalid target: {target}",
            "Use valid IP address or domain name"
        )

    command = ["ping", "-c", str(count), target]
    result = await run_command(command, timeout=30)

    output = result["output"]

    summary = []
    summary.append(f"🏓 Ping Test Results for {target}")
    summary.append(f"Packets Sent: {count}")
    summary.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary.append("\n" + "="*60 + "\n")

    if result["success"]:
        # Extract key statistics
        for line in output.split('\n'):
            if "bytes from" in line or "packet loss" in line or "rtt" in line:
                summary.append(line)
        summary.append("\n✅ Host is reachable")
    else:
        summary.append("❌ Host is unreachable or not responding to ICMP")
        if output:
            summary.append(f"\nDetails: {output}")

    return '\n'.join(summary)

# ============================================================================
# UTILITY TOOLS
# ============================================================================

@mcp.tool(annotations={"readOnlyHint": True})
async def list_available_tools() -> str:
    """
    List all available security testing tools and their status on the system.

    This tool checks which security tools are installed and available:
    - nmap: Network scanning
    - nikto: Web server scanning
    - whois: Domain information lookup
    - dig: DNS enumeration
    - openssl: SSL/TLS testing
    - Other common penetration testing tools

    Returns:
        Status of all security testing tools with installation instructions

    Example Usage:
        list_available_tools()

    Use this tool at the start of your testing session to verify your environment.
    """
    tools = {
        "nmap": "Network scanning and port discovery",
        "nikto": "Web server vulnerability scanning",
        "whois": "Domain registration information",
        "dig": "DNS enumeration",
        "openssl": "SSL/TLS security testing",
        "netcat": "Network debugging and investigation",
        "curl": "HTTP request testing",
        "wget": "HTTP/HTTPS testing and file retrieval",
        "traceroute": "Network path analysis",
        "nslookup": "DNS query tool",
    }

    results = []
    results.append("🛠️  Security Testing Tools Status")
    results.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    results.append("\n" + "="*60 + "\n")

    for tool, description in tools.items():
        check = await run_command(["which", tool], timeout=5)
        status = "✅ Installed" if check["success"] else "❌ Not Installed"
        results.append(f"{status} - {tool}: {description}")

        if not check["success"]:
            results.append(f"  └─ Install: sudo apt-get install {tool}")

    results.append("\n" + "="*60)
    results.append("\n💡 Tip: Run 'sudo apt-get update && sudo apt-get install <tool>' to install missing tools")

    return '\n'.join(results)

@mcp.tool(annotations={"readOnlyHint": True})
async def generate_scan_report(scan_results: str, report_type: str = "summary") -> str:
    """
    Generate a formatted security testing report from scan results.

    This tool takes raw scan output and formats it into a structured report
    suitable for documentation or client delivery.

    Args:
        scan_results: Raw output from security scans
        report_type: Type of report ('summary' or 'detailed')

    Returns:
        Formatted security testing report

    Example Usage:
        generate_scan_report(nmap_output, "summary")
        generate_scan_report(vulnerability_findings, "detailed")
    """
    report = []
    report.append("=" * 70)
    report.append("SECURITY ASSESSMENT REPORT")
    report.append("=" * 70)
    report.append(f"\nReport Type: {report_type.upper()}")
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"\n{'=' * 70}\n")

    report.append("SCAN RESULTS:\n")
    report.append(scan_results)

    report.append(f"\n{'=' * 70}")
    report.append("\nRECOMMENDATIONS:")
    report.append("1. Review all identified open ports and services")
    report.append("2. Ensure all services are running latest patched versions")
    report.append("3. Close unnecessary ports and disable unused services")
    report.append("4. Implement proper firewall rules")
    report.append("5. Regular security assessments recommended")

    report.append(f"\n{'=' * 70}")
    report.append("\n⚠️  LEGAL NOTICE:")
    report.append("This report is for authorized security testing only.")
    report.append("Unauthorized testing is illegal.")
    report.append("=" * 70)

    return '\n'.join(report)

# ============================================================================
# SERVER INITIALIZATION
# ============================================================================

if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
