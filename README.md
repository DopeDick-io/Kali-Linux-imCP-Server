# Kali Linux Security Testing MCP Server

An MCP (Model Context Protocol) server that provides AI agents with authorized network security testing capabilities on Kali Linux.

## ⚠️ CRITICAL LEGAL NOTICE

**THIS TOOL IS FOR AUTHORIZED SECURITY TESTING ONLY**

- You MUST have explicit written permission to test any network or system
- Unauthorized network scanning and penetration testing is ILLEGAL
- You are solely responsible for ensuring you have proper authorization
- Misuse of this tool may result in criminal prosecution
- This tool is intended for professional security testers, network engineers, and authorized penetration testers

## 🎯 Purpose

This MCP server enables AI agents to assist with authorized network security testing workflows by providing tools for:

- **Network Reconnaissance**: Host discovery and network mapping
- **Port Scanning**: Identify open ports and services
- **Service Enumeration**: Detect service versions and configurations
- **DNS Analysis**: Enumerate DNS records and infrastructure
- **SSL/TLS Testing**: Assess certificate and encryption security
- **Web Server Scanning**: Identify web application vulnerabilities
- **Information Gathering**: WHOIS and domain intelligence

## 🛠️ Features

### Network Scanning Tools
- `nmap_scan` - Comprehensive network scanning with multiple scan types
- `port_scan` - Targeted port scanning
- `service_enumeration` - Detailed service detection and version identification
- `ping_host` - Connectivity testing

### DNS and Domain Intelligence
- `whois_lookup` - Domain registration information
- `dns_enumeration` - Complete DNS record enumeration

### Security Assessment
- `ssl_test` - SSL/TLS configuration testing
- `web_server_scan` - Web server vulnerability scanning with Nikto

### Utilities
- `get_network_interfaces` - Local interface information
- `list_available_tools` - Check tool availability
- `generate_scan_report` - Format results into professional reports

## 📋 Prerequisites

### System Requirements
- Kali Linux (or other Debian-based Linux distribution)
- Python 3.8 or higher
- Root/sudo access (for some scanning operations)

### Required Security Tools
The following tools must be installed on your system:

```bash
sudo apt-get update
sudo apt-get install -y \
    nmap \
    nikto \
    whois \
    dnsutils \
    openssl \
    net-tools \
    iputils-ping
```

## 🚀 Installation

### Step 1: Clone or Download

Download the MCP server file to your Kali Linux system:

```bash
# Create directory for MCP server
mkdir -p ~/mcp-servers/kali-security
cd ~/mcp-servers/kali-security

# Copy the server file (kali_security_mcp.py) here
```

### Step 2: Install Python Dependencies

```bash
# Install MCP SDK and dependencies
pip install mcp pydantic

# Or use requirements.txt
pip install -r requirements.txt
```

### Step 3: Make Server Executable

```bash
chmod +x kali_security_mcp.py
```

### Step 4: Test Installation

```bash
# Check if server can start (will hang waiting for input - this is normal)
# Press Ctrl+C to exit
python3 kali_security_mcp.py

# Better: Verify syntax
python3 -m py_compile kali_security_mcp.py
```

## ⚙️ Configuration

### For Claude Desktop

Add this configuration to your Claude Desktop config file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Linux**: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "kali-security-testing": {
      "command": "python3",
      "args": ["/path/to/kali_security_mcp.py"],
      "env": {}
    }
  }
}
```

Replace `/path/to/kali_security_mcp.py` with the actual path to your server file.

### For Other MCP Clients

Configure according to your MCP client's documentation, using:
- **Command**: `python3`
- **Args**: `["/path/to/kali_security_mcp.py"]`
- **Transport**: stdio

## 📖 Usage Examples

Once configured, you can interact with the MCP server through your AI agent. Here are some example workflows:

### Example 1: Quick Network Scan

```
User: "Scan my test network at 192.168.1.0/24 for active hosts"

AI Agent: [Calls nmap_scan with target="192.168.1.0/24", scan_type="quick"]
```

### Example 2: Web Server Assessment

```
User: "I need to test my web server at https://testserver.example.com for SSL issues"

AI Agent: [Calls ssl_test with target="testserver.example.com", port=443]
```

### Example 3: Comprehensive Port Analysis

```
User: "Check if my server at 10.0.0.5 has common vulnerable services open"

AI Agent:
1. [Calls port_scan with common vulnerable ports]
2. [For each open port, calls service_enumeration]
3. [Generates summary of findings]
```

### Example 4: DNS Infrastructure Mapping

```
User: "Map the DNS infrastructure for my domain testdomain.com"

AI Agent:
1. [Calls dns_enumeration with record_type="ALL"]
2. [Calls whois_lookup for registration info]
3. [Presents comprehensive DNS map]
```

## 🔧 Available Tools

### nmap_scan
Perform network scanning with multiple scan types:
- `quick`: Fast scan of common ports
- `full`: All 65535 ports
- `stealth`: SYN stealth scan
- `service`: Service version detection
- `os`: Operating system detection

### port_scan
Scan specific ports on a target:
- Supports single ports: "80"
- Multiple ports: "80,443,8080"
- Port ranges: "1-1000"

### service_enumeration
Deep service analysis on specific ports:
- Service name and version
- Protocol details
- Known vulnerabilities

### whois_lookup
Domain registration information:
- Registrar details
- Registration dates
- Name servers
- Contact information

### dns_enumeration
Complete DNS record enumeration:
- A, AAAA, MX, NS, TXT, SOA, CNAME records
- Infrastructure mapping
- Email server identification

### ssl_test
SSL/TLS security assessment:
- Certificate validation
- Protocol version testing
- Cipher strength analysis
- Weak protocol detection

### web_server_scan
Comprehensive web server testing with Nikto:
- Vulnerability detection
- Misconfiguration identification
- Dangerous files and directories
- Server version analysis

### ping_host
Basic connectivity testing:
- Reachability check
- Latency measurement
- Packet loss detection

### get_network_interfaces
Local system interface information:
- Interface names
- IP addresses
- MAC addresses
- Interface status

### list_available_tools
Check tool installation status:
- Verify all required tools
- Installation instructions
- Tool availability report

### generate_scan_report
Format scan results into professional reports:
- Summary or detailed format
- Structured findings
- Recommendations
- Documentation-ready output

## 🔒 Security Best Practices

### Authorization Documentation
1. **Always obtain written authorization** before testing
2. **Document scope** of authorized testing
3. **Keep authorization letters** on file
4. **Verify IP ranges** and domains are in scope
5. **Get approval** for each testing phase

### Safe Testing Guidelines
1. **Start with passive reconnaissance** (WHOIS, DNS)
2. **Use non-intrusive scans** initially
3. **Respect rate limits** and system resources
4. **Test during approved windows** only
5. **Monitor for unintended impacts**
6. **Document all activities**

### Recommended Workflow
```
1. Verify Authorization
   ↓
2. Passive Information Gathering (WHOIS, DNS)
   ↓
3. Network Discovery (Ping sweep)
   ↓
4. Port Scanning (Start with quick scans)
   ↓
5. Service Enumeration
   ↓
6. Vulnerability Assessment
   ↓
7. Report Generation
```

## 🐛 Troubleshooting

### Permission Denied Errors

Some scan types require root privileges:

```bash
# Run specific scans with sudo
sudo python3 kali_security_mcp.py

# Or configure MCP client to run with sudo
```

### Tool Not Found Errors

Install missing tools:

```bash
# Check which tools are missing
python3 kali_security_mcp.py

# Install missing tools
sudo apt-get install <tool-name>
```

### Timeout Issues

For large networks or slow targets:
- Use smaller IP ranges
- Increase scan timeout in code if needed
- Use quick scan types first

### Network Connectivity

Ensure your Kali system has network access:

```bash
# Test connectivity
ping 8.8.8.8

# Check interfaces
ip addr show

# Check routing
ip route show
```

## 📊 Example Session

Here's a complete example of assessing a test environment:

```
User: "I need to perform a security assessment of my test lab at 192.168.100.0/24.
       Start with host discovery, then scan open ports on active hosts,
       and check for common vulnerabilities."

AI Agent Response:

Step 1: Checking available tools...
[Calls list_available_tools]
✅ All required tools are installed

Step 2: Discovering active hosts...
[Calls nmap_scan with target="192.168.100.0/24", scan_type="quick"]
Found 5 active hosts:
- 192.168.100.1 (Gateway)
- 192.168.100.10 (Web Server)
- 192.168.100.20 (Database Server)
- 192.168.100.30 (File Server)
- 192.168.100.40 (Workstation)

Step 3: Scanning web server for open ports...
[Calls port_scan with target="192.168.100.10", ports="1-1000"]
Open ports found: 22, 80, 443

Step 4: Enumerating services...
[Calls service_enumeration for each open port]
- Port 22: OpenSSH 8.2
- Port 80: Apache 2.4.41
- Port 443: Apache 2.4.41 (SSL)

Step 5: Testing SSL configuration...
[Calls ssl_test with target="192.168.100.10"]
⚠️  WARNING: TLS 1.0 is supported (should be disabled)
✅ Certificate is valid
✅ Strong ciphers available

Step 6: Scanning web server for vulnerabilities...
[Calls web_server_scan with target="http://192.168.100.10"]
Found 3 potential issues:
1. Server version disclosed in headers
2. Directory listing enabled on /backup
3. Outdated Apache version

Step 7: Generating report...
[Calls generate_scan_report]
[Presents comprehensive report with findings and recommendations]
```

## 🤝 Contributing

This is a specialized tool for security professionals. If you have suggestions for improvements:

1. Ensure changes maintain security and ethical standards
2. Add appropriate authorization warnings
3. Test thoroughly on isolated networks
4. Document new features clearly

## 📄 License

This tool is provided for authorized security testing only. Users are responsible for ensuring legal compliance in their jurisdiction.

## ⚖️ Disclaimer

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND. THE AUTHORS AND COPYRIGHT HOLDERS ARE NOT RESPONSIBLE FOR ANY MISUSE, ILLEGAL ACTIVITIES, OR DAMAGES ARISING FROM THE USE OF THIS SOFTWARE.

BY USING THIS SOFTWARE, YOU AGREE TO:
- Only use it for authorized security testing
- Obtain proper written authorization before testing
- Comply with all applicable laws and regulations
- Take full responsibility for your actions
- Hold the authors harmless from any consequences of your use

## 📞 Support

For issues or questions:
1. Verify you have proper authorization for your testing
2. Check the troubleshooting section
3. Ensure all required tools are installed
4. Review MCP protocol documentation at https://modelcontextprotocol.io

## 🔗 Resources

- [MCP Protocol Documentation](https://modelcontextprotocol.io)
- [Kali Linux Documentation](https://www.kali.org/docs/)
- [Nmap Documentation](https://nmap.org/docs.html)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [SANS Penetration Testing Resources](https://www.sans.org/cyber-security-courses/penetration-testing/)

---

**Remember: With great power comes great responsibility. Always test ethically and legally.**
