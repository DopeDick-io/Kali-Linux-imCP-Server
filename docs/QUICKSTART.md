# Quick Start Guide - Kali Security Testing MCP Server

## 🚀 5-Minute Setup

### Step 1: Install Dependencies (2 minutes)
```bash
# Update system
sudo apt-get update

# Install required security tools
sudo apt-get install -y nmap nikto whois dnsutils openssl net-tools iputils-ping

# Install Python dependencies
pip install mcp pydantic
```

### Step 2: Setup MCP Server (1 minute)
```bash
# Create directory
mkdir -p ~/mcp-servers/kali-security
cd ~/mcp-servers/kali-security

# Copy kali_security_mcp.py to this directory

# Make executable
chmod +x kali_security_mcp.py

# Test it works
python3 -m py_compile kali_security_mcp.py
```

### Step 3: Configure Claude Desktop (2 minutes)
```bash
# Edit config file
# macOS: ~/Library/Application Support/Claude/claude_desktop_config.json
# Linux: ~/.config/Claude/claude_desktop_config.json

# Add this configuration (update path):
{
  "mcpServers": {
    "kali-security-testing": {
      "command": "python3",
      "args": ["/home/YOUR_USERNAME/mcp-servers/kali-security/kali_security_mcp.py"],
      "env": {}
    }
  }
}

# Restart Claude Desktop
```

## 📋 Pre-Testing Checklist

Before starting any security assessment:

- [ ] **Authorization**: Do you have written permission?
- [ ] **Scope**: Are you clear on what's in scope?
- [ ] **Time Window**: Are you testing during approved hours?
- [ ] **Tools Ready**: Run `list_available_tools` to verify
- [ ] **Network Access**: Can you reach the target?
- [ ] **Documentation**: Ready to log all activities?

## 🎯 Common Workflows

### Workflow 1: Quick Network Assessment
```
"I need to quickly assess my test network 192.168.1.0/24"

AI will:
1. Discover active hosts
2. Scan common ports
3. Identify running services
4. Provide summary
```

### Workflow 2: Web Application Testing
```
"Test my web application at https://testapp.example.com for common issues"

AI will:
1. Check SSL/TLS configuration
2. Scan for web server vulnerabilities
3. Test for common misconfigurations
4. Generate findings report
```

### Workflow 3: Service Enumeration
```
"I found a server at 10.0.0.5 with port 8080 open. What's running on it?"

AI will:
1. Perform service detection
2. Identify version information
3. Check for known vulnerabilities
4. Suggest next steps
```

### Workflow 4: DNS and Domain Intel
```
"Map out the infrastructure for domain example.com"

AI will:
1. Perform WHOIS lookup
2. Enumerate all DNS records
3. Map mail servers
4. Identify name servers
5. Create infrastructure diagram
```

### Workflow 5: Comprehensive Audit
```
"Perform a full security audit of my DMZ at 172.16.0.0/24"

AI will:
1. Discover all hosts
2. Map all open ports
3. Enumerate all services
4. Test SSL/TLS on HTTPS services
5. Scan web servers
6. Generate comprehensive report
```

## 🛠️ Tool Quick Reference

| Tool | Use When... | Example |
|------|-------------|---------|
| `nmap_scan` | Need to discover hosts or scan networks | Scan subnet for active hosts |
| `port_scan` | Need to check specific ports | Check if SSH (22) is open |
| `service_enumeration` | Need version of a service | Get Apache version on port 80 |
| `whois_lookup` | Need domain registration info | Find domain owner |
| `dns_enumeration` | Need to map DNS infrastructure | Find all subdomains |
| `ssl_test` | Need to check HTTPS security | Verify certificate validity |
| `web_server_scan` | Need to find web vulnerabilities | Check for common web issues |
| `ping_host` | Need to check connectivity | Is host alive? |
| `get_network_interfaces` | Need to see your interfaces | What IPs do I have? |
| `list_available_tools` | Need to verify setup | Are all tools installed? |

## 💬 Example Prompts

### Discovery Phase
- "Find all active hosts on my network 192.168.1.0/24"
- "What services are running on 10.0.0.5?"
- "Map the network infrastructure for my lab"

### Enumeration Phase
- "Scan all ports on the web server at 192.168.1.10"
- "What version of SSH is running on port 22?"
- "Enumerate all DNS records for testdomain.com"

### Assessment Phase
- "Check the SSL configuration on https://secure.example.com"
- "Scan my web server for common vulnerabilities"
- "Test if my mail server has proper SPF and DKIM records"

### Reporting Phase
- "Generate a summary report of today's findings"
- "Create a detailed report of the web server assessment"
- "List all critical findings from the network scan"

## ⚠️ Safety Tips

### DO:
✅ Always get written authorization first
✅ Start with passive reconnaissance
✅ Use less intrusive scans first
✅ Document everything
✅ Test during approved windows
✅ Keep backups of important findings
✅ Follow up on critical issues immediately

### DON'T:
❌ Scan networks without authorization
❌ Use aggressive scan types without permission
❌ Test production systems without approval
❌ Share findings before clearing with stakeholders
❌ Assume you have permission
❌ Forget to document your activities

## 🔍 Interpreting Results

### Open Ports
- **Common Services**: Normal to see 80/443 (web), 22 (SSH), 25 (SMTP)
- **Unusual Ports**: Investigate high-numbered ports
- **Filtered**: Firewall may be blocking

### Service Versions
- **Outdated**: High priority for patching
- **EOL**: End-of-life software is critical risk
- **Latest**: Generally good, but verify

### SSL/TLS Issues
- **Weak Protocols**: TLS 1.0/1.1 should be disabled
- **Expired Certs**: Immediate action needed
- **Self-Signed**: May be acceptable for internal use

### Web Findings
- **Info Disclosure**: Usually low risk
- **Misconfigurations**: Medium risk
- **Known Vulns**: High risk - patch immediately

## 🐛 Common Issues

### "Permission Denied" on Scans
**Problem**: Some scans need root access
**Solution**: Run specific operations with sudo or configure MCP to use sudo

### "Tool Not Found"
**Problem**: Security tool not installed
**Solution**: `sudo apt-get install <tool-name>`

### "Connection Timeout"
**Problem**: Target not responding
**Solution**: Check connectivity with ping_host, verify target is correct

### "Too Many Results"
**Problem**: Scan returned massive output
**Solution**: Use more specific targeting or filters

## 📊 Sample Session Output

```
User: "I need to assess my test server at 192.168.100.50"

AI: I'll help you assess your test server. Let me start with a comprehensive scan.

Step 1: Verifying connectivity...
✅ Host 192.168.100.50 is reachable (2.3ms latency)

Step 2: Scanning for open ports...
Found 4 open ports:
- 22/tcp (SSH)
- 80/tcp (HTTP)
- 443/tcp (HTTPS)
- 3306/tcp (MySQL)

Step 3: Service enumeration...
- Port 22: OpenSSH 8.2p1 Ubuntu
- Port 80: Apache/2.4.41 (Ubuntu)
- Port 443: Apache/2.4.41 (Ubuntu) - SSL/TLS
- Port 3306: MySQL 8.0.25

Step 4: SSL/TLS testing on port 443...
✅ Certificate is valid (expires in 87 days)
⚠️  TLS 1.1 is supported (should be disabled)
✅ Strong cipher suites available

Step 5: Web server security scan...
Found 2 issues:
1. Server version disclosed in HTTP headers
2. Directory listing enabled on /backup/

Recommendations:
1. Disable TLS 1.1 (keep only TLS 1.2+)
2. Hide server version in HTTP headers
3. Disable directory listing
4. Ensure MySQL is not accessible from internet (port 3306)
5. Keep all services updated to latest versions

Would you like me to generate a detailed report?
```

## 🎓 Learning Resources

### Understanding Scan Results
- [Nmap Port States](https://nmap.org/book/man-port-scanning-basics.html)
- [Common Services and Ports](https://www.iana.org/assignments/service-names-port-numbers/)
- [SSL/TLS Best Practices](https://wiki.mozilla.org/Security/Server_Side_TLS)

### Security Testing Methodology
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [PTES Technical Guidelines](http://www.pentest-standard.org/index.php/Main_Page)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)

### Kali Linux Resources
- [Kali Tools Documentation](https://www.kali.org/tools/)
- [Kali Training](https://www.kali.org/docs/)
- [Kali Community Forums](https://forums.kali.org/)

## 🎯 Next Steps

After initial setup:

1. **Practice on Test Labs**
   - Set up your own vulnerable VMs
   - Try HackTheBox or similar platforms
   - Practice with Docker containers

2. **Expand Your Knowledge**
   - Learn about different scan types
   - Understand service fingerprinting
   - Study common vulnerabilities

3. **Refine Your Workflow**
   - Create custom prompt templates
   - Build your own checklists
   - Document your methodology

4. **Stay Updated**
   - Keep tools updated: `sudo apt-get update && sudo apt-get upgrade`
   - Follow security news
   - Learn about new vulnerabilities

---

**Ready to start? Just ask your AI agent: "List available security testing tools"**
