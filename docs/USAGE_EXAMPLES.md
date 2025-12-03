# Usage Examples and Scenarios

Real-world examples of how to use the Kali Security Testing MCP Server in your daily workflow as a network engineer or security professional.

## 🎯 Scenario 1: New Server Deployment Assessment

**Context**: Your company is deploying a new web server, and you need to verify its security configuration before going live.

**Target**: 192.168.10.50 (web server in staging)

### Conversation Flow:

```
You: "I need to assess a new web server at 192.168.10.50 before we deploy it to production.
      Can you help me verify it's properly secured?"

AI: I'll help you perform a comprehensive pre-deployment security assessment. Let me start
    by checking connectivity and then scan for potential issues.

    [Performs ping_host]
    ✅ Server is reachable with 1.2ms latency

    [Performs nmap_scan with scan_type="service"]
    Found the following open ports:
    - Port 22: OpenSSH 8.9p1
    - Port 80: Apache/2.4.54
    - Port 443: Apache/2.4.54 (HTTPS)

    [Performs ssl_test]
    SSL/TLS Configuration:
    ✅ Certificate is valid and trusted
    ✅ Only TLS 1.2 and 1.3 enabled (good!)
    ✅ Strong cipher suites configured
    ✅ No weak protocol support

    [Performs web_server_scan]
    Web Server Security Findings:
    1. ⚠️  Server version disclosure in HTTP headers
    2. ⚠️  X-Frame-Options header not set
    3. ✅ No outdated software detected
    4. ✅ No dangerous files found

    Assessment Summary:
    Overall: GOOD - Server is mostly secure with minor improvements needed

    Recommendations before deployment:
    1. Hide Apache version in HTTP headers (ServerTokens Prod)
    2. Add security headers (X-Frame-Options, X-Content-Type-Options, CSP)
    3. Ensure SSH key-only authentication is enabled
    4. Verify firewall rules are in place

    Would you like me to generate a detailed pre-deployment report?
```

---

## 🎯 Scenario 2: Investigating Suspicious Network Activity

**Context**: Your IDS flagged unusual traffic to port 8080 on an internal server. You need to investigate.

**Target**: 10.0.5.15

### Conversation Flow:

```
You: "Our IDS flagged traffic to 10.0.5.15 on port 8080. Can you help me investigate
      what's running on that port?"

AI: I'll investigate the suspicious activity on port 8080. Let me gather information
    about this service.

    [Performs service_enumeration on port 8080]

    Service Detection Results:
    - Port: 8080/tcp
    - State: OPEN
    - Service: Apache Tomcat/Coyote JSP engine 1.1
    - Version: Tomcat 7.0.42
    - OS: Linux 3.x

    ⚠️  CRITICAL FINDINGS:
    1. Apache Tomcat 7.0.42 is severely outdated (released 2013)
    2. Multiple critical CVEs affect this version:
       - CVE-2017-12615 (Remote Code Execution)
       - CVE-2016-6816 (Information Disclosure)
       - CVE-2013-4590 (Security Manager Bypass)

    [Performs web_server_scan on port 8080]

    Additional Findings:
    - Default Tomcat admin console accessible
    - Manager application exposed
    - Example applications still installed

    RISK LEVEL: CRITICAL

    Immediate Actions Required:
    1. Isolate this server from the network immediately
    2. Update Tomcat to latest version (10.1.x)
    3. Remove default applications and manager interface
    4. Implement proper access controls
    5. Review logs for potential compromise
    6. Consider rebuilding the server from secure baseline

    Would you like me to check if there are other servers with similar issues?
```

---

## 🎯 Scenario 3: Quarterly Network Audit

**Context**: Time for quarterly security audit of your office network.

**Target**: 172.16.0.0/24 (office network)

### Conversation Flow:

```
You: "I need to perform our quarterly security audit on the office network 172.16.0.0/24.
      Can you help me scan for hosts, identify services, and flag any issues?"

AI: I'll perform a comprehensive quarterly audit of your office network. This will
    take several minutes.

    Phase 1: Network Discovery
    [Performs nmap_scan with scan_type="quick"]

    Discovered 24 active hosts:
    - 5 workstations (172.16.0.10-14)
    - 3 servers (172.16.0.20-22)
    - 2 printers (172.16.0.30-31)
    - 1 router (172.16.0.1)
    - 1 switch (172.16.0.2)
    - 12 other devices

    Phase 2: Service Enumeration (High-Value Targets)
    [Performs detailed scans on servers]

    Server 1 (172.16.0.20 - File Server):
    - Port 22: SSH (OpenSSH 8.9)
    - Port 139/445: SMB (Samba 4.15)
    - Port 80: HTTP (nginx 1.22)
    Status: ✅ All services up to date

    Server 2 (172.16.0.21 - Database Server):
    - Port 22: SSH (OpenSSH 8.9)
    - Port 5432: PostgreSQL 14.5
    ⚠️  Issue: PostgreSQL accessible on network (should be localhost only)

    Server 3 (172.16.0.22 - Web Server):
    - Port 22: SSH (OpenSSH 8.9)
    - Port 80: HTTP (Apache 2.4.54)
    - Port 443: HTTPS (Apache 2.4.54)
    [Performs ssl_test]
    ✅ SSL configuration is strong
    [Performs web_server_scan]
    ⚠️  Found: Directory listing enabled on /backups

    Phase 3: Security Findings Summary

    Critical Issues (Immediate Action):
    - None found ✅

    High Priority:
    1. PostgreSQL on 172.16.0.21 exposed on network
    2. Directory listing on web server backup folder

    Medium Priority:
    3. 3 workstations running outdated OS versions
    4. Printer at 172.16.0.30 using default credentials (common issue)

    Low Priority:
    5. SSH banner disclosure on all servers
    6. HTTP redirect to HTTPS not enforced on web server

    Recommendations:
    1. Restrict PostgreSQL to localhost or specific IPs
    2. Disable directory listing on web server
    3. Schedule OS updates for affected workstations
    4. Change default printer credentials
    5. Review and update SSH banners
    6. Enforce HTTPS redirect

    Compared to Last Quarter:
    ✅ 2 previously identified issues resolved
    ⚠️  2 new issues identified

    Overall Security Posture: GOOD
    Trend: Stable

    Would you like me to generate a detailed audit report with remediation timeline?
```

---

## 🎯 Scenario 4: SSL/TLS Certificate Expiration Check

**Context**: Proactive monitoring of SSL certificates across your infrastructure.

**Targets**: Multiple HTTPS services

### Conversation Flow:

```
You: "Can you check the SSL certificates on our public-facing services to make sure
      none are about to expire? Check www.example.com, api.example.com, and
      mail.example.com"

AI: I'll check the SSL certificates on all three domains for expiration and security.

    [Performs ssl_test on www.example.com]
    🌐 www.example.com:443
    ✅ Certificate is valid
    📅 Issued: 2024-07-15
    📅 Expires: 2025-07-15 (267 days remaining)
    🔐 Protocol: TLS 1.3
    🔐 Cipher: TLS_AES_256_GCM_SHA384
    ✅ No security issues detected

    [Performs ssl_test on api.example.com]
    🌐 api.example.com:443
    ✅ Certificate is valid
    📅 Issued: 2024-07-15
    📅 Expires: 2025-07-15 (267 days remaining)
    🔐 Protocol: TLS 1.3
    🔐 Cipher: TLS_AES_256_GCM_SHA384
    ✅ Same certificate as www.example.com (SAN certificate - good!)

    [Performs ssl_test on mail.example.com]
    🌐 mail.example.com:443
    ⚠️  Certificate is valid but expiring soon!
    📅 Issued: 2024-04-23
    📅 Expires: 2025-04-23 (183 days remaining)
    🔐 Protocol: TLS 1.2
    🔐 Cipher: ECDHE-RSA-AES256-GCM-SHA384
    ⚠️  TLS 1.1 is supported (should be disabled)

    Summary:
    ✅ www.example.com - Secure, expires in 267 days
    ✅ api.example.com - Secure, expires in 267 days
    ⚠️  mail.example.com - Expires in 183 days, has TLS 1.1 enabled

    Recommendations:
    1. Schedule renewal for mail.example.com certificate (starts in ~150 days)
    2. Disable TLS 1.1 support on mail.example.com
    3. Consider switching mail.example.com to TLS 1.3
    4. All certificates should be renewed at least 30 days before expiration

    Would you like me to set up a reminder schedule for certificate renewals?
```

---

## 🎯 Scenario 5: DNS Configuration Verification

**Context**: Recently migrated email services and need to verify DNS records are correct.

**Target**: company-domain.com

### Conversation Flow:

```
You: "We just migrated our email to Microsoft 365. Can you verify our DNS records
      are configured correctly for company-domain.com?"

AI: I'll check all your DNS records to verify the Microsoft 365 email migration is
    properly configured.

    [Performs dns_enumeration with record_type="ALL"]

    📋 DNS Records for company-domain.com:

    A Records:
    company-domain.com.          → 203.0.113.10
    www.company-domain.com.      → 203.0.113.10

    MX Records (Mail Servers):
    Priority 0:  company-domain-com.mail.protection.outlook.com ✅

    [Performs dns_enumeration specifically for TXT records]

    TXT Records:
    1. SPF Record:
       "v=spf1 include:spf.protection.outlook.com -all" ✅

    2. DMARC Record:
       "_dmarc.company-domain.com"
       "v=DMARC1; p=quarantine; rua=mailto:dmarc@company-domain.com" ✅

    3. DKIM Record:
       "selector1._domainkey.company-domain.com"
       [Microsoft DKIM signature present] ✅

    4. Domain Verification:
       "MS=ms12345678" ✅

    NS Records (Name Servers):
    ns1.hosting-provider.com
    ns2.hosting-provider.com

    SOA Record:
    Primary NS: ns1.hosting-provider.com
    Contact: admin@company-domain.com

    Microsoft 365 Configuration Check:
    ✅ MX record points to Microsoft 365
    ✅ SPF record includes Microsoft 365 servers
    ✅ DMARC policy is set (quarantine)
    ✅ DKIM signing is configured
    ✅ Domain verification complete

    Additional Checks:
    [Performs whois_lookup]
    ✅ Domain expires in 342 days
    ✅ Name servers are properly configured

    Overall: ✅ Microsoft 365 email migration is properly configured!

    Optional Improvements:
    1. Consider upgrading DMARC policy from "quarantine" to "reject" after monitoring
    2. Add backup MX record for redundancy (optional with M365)
    3. Set up DNS monitoring for record changes

    Email Configuration Status: VERIFIED AND OPERATIONAL

    Would you like me to test actual email delivery to verify everything works?
```

---

## 🎯 Scenario 6: Vulnerability Assessment After Patch Tuesday

**Context**: Microsoft Patch Tuesday just passed. Need to verify all systems are patched.

**Target**: Multiple Windows servers

### Conversation Flow:

```
You: "Patch Tuesday was last week. Can you help me verify our Windows servers
      are all patched and identify any that might be vulnerable?"

AI: I'll scan your Windows servers to identify versions and check for known
    vulnerabilities. What's the IP range of your Windows servers?

You: "They're at 192.168.50.10 through 192.168.50.25"

AI: [Performs nmap_scan on 192.168.50.10-25 with os detection]

    Discovered 12 Windows servers:

    [For each server, performs service_enumeration on common Windows ports]

    Server Inventory:

    192.168.50.10 - DC01 (Domain Controller)
    - OS: Windows Server 2022 Build 20348
    - Services: DNS, Kerberos, LDAP, SMB
    - RDP Version: 10.0.20348
    ✅ Latest build (patched)

    192.168.50.11 - DC02 (Domain Controller)
    - OS: Windows Server 2022 Build 20348
    - Services: DNS, Kerberos, LDAP, SMB
    - RDP Version: 10.0.20348
    ✅ Latest build (patched)

    192.168.50.12 - FILE01 (File Server)
    - OS: Windows Server 2019 Build 17763
    - Services: SMB, Print Spooler
    - RDP Version: 10.0.17763
    ⚠️  Build is 3 months old - patches available

    192.168.50.13 - WEB01 (Web Server)
    - OS: Windows Server 2019 Build 17763
    - Services: IIS 10.0, HTTP, HTTPS
    - RDP Version: 10.0.17763
    ⚠️  Build is 3 months old - patches available

    192.168.50.14 - SQL01 (Database Server)
    - OS: Windows Server 2022 Build 20348
    - Services: SQL Server, SMB
    - RDP Version: 10.0.20348
    ✅ Latest build (patched)

    [... continues for remaining servers ...]

    Patch Status Summary:
    ✅ Patched (Latest): 8 servers
    ⚠️  Outdated (Need Patching): 4 servers
    ❌ Critical (Very Outdated): 0 servers

    Servers Requiring Immediate Patching:
    1. FILE01 (192.168.50.12) - 3 months behind
    2. WEB01 (192.168.50.13) - 3 months behind
    3. APP01 (192.168.50.15) - 2 months behind
    4. BACKUP01 (192.168.50.20) - 3 months behind

    Known Vulnerabilities in Outdated Builds:
    - CVE-2024-XXXX (RCE in Print Spooler) - Affects FILE01
    - CVE-2024-YYYY (Privilege Escalation) - Affects all outdated

    Recommendations:
    1. URGENT: Patch FILE01, WEB01, APP01, BACKUP01 within 48 hours
    2. Schedule maintenance window for patching
    3. Test patches in staging environment first
    4. Verify backup before patching
    5. Set up automatic patch monitoring

    Patch Compliance: 67% (8 out of 12 servers)
    Target Compliance: 100%

    Would you like me to create a patching schedule and track compliance?
```

---

## 🎯 Scenario 7: Remote Worker VPN Security Check

**Context**: Employee reports slow VPN. Need to check VPN server security while troubleshooting.

**Target**: vpn.company.com

### Conversation Flow:

```
You: "An employee is having VPN issues. Can you check our VPN server at
      vpn.company.com and make sure it's configured securely while I troubleshoot?"

AI: I'll assess the VPN server's security configuration and identify any potential
    issues that might also be causing performance problems.

    [Performs dns_enumeration to get IP]
    VPN Server IP: 203.0.113.50

    [Performs nmap_scan]
    Open Ports Detected:
    - Port 443/tcp (HTTPS - VPN Access)
    - Port 1194/tcp (OpenVPN)
    - Port 500/udp (IKE/IPsec)
    - Port 4500/udp (IPsec NAT-T)
    - Port 22/tcp (SSH) ⚠️

    [Performs ssl_test]
    SSL/TLS Configuration (Port 443):
    ✅ Certificate is valid (expires in 145 days)
    ✅ TLS 1.3 enabled
    ✅ TLS 1.2 enabled
    ⚠️  TLS 1.1 is supported (should be disabled)
    ❌ TLS 1.0 is supported (MUST be disabled - security risk!)
    🔐 Strong ciphers available
    ⚠️  Some weak ciphers also accepted

    [Performs service_enumeration]
    VPN Service Details:
    - OpenVPN 2.5.8 (Latest: 2.6.8) ⚠️
    - OpenSSL 1.1.1 (Outdated, should use 3.x) ⚠️

    SSH Access Found:
    - Port 22 open to internet ❌ (Should be restricted)
    - OpenSSH 8.2 (Outdated) ⚠️

    Security Issues Identified:

    Critical:
    ❌ SSH accessible from internet without IP restrictions
    ❌ TLS 1.0 enabled (MUST be disabled)

    High Priority:
    ⚠️  TLS 1.1 enabled (should be disabled)
    ⚠️  OpenVPN version is outdated
    ⚠️  OpenSSL version is outdated
    ⚠️  Weak SSL ciphers accepted

    Performance Concerns:
    ⚠️  Old OpenSSL may have performance issues
    ⚠️  Weak cipher negotiation can slow connections

    Recommendations:

    Immediate Actions (Security):
    1. Restrict SSH access to specific admin IPs only
    2. Disable TLS 1.0 and 1.1
    3. Remove weak cipher suites
    4. Update OpenVPN to 2.6.8
    5. Update OpenSSL to 3.x

    Performance Improvements:
    1. Upgrading OpenSSL should improve performance
    2. Consider enabling chacha20-poly1305 cipher (faster on mobile)
    3. Review VPN server resources (CPU/bandwidth)

    Security Posture: CONCERNING
    Performance Impact: MODERATE

    The slow VPN might be related to cipher negotiation with outdated protocols.
    Fixing security issues will likely improve performance.

    Would you like me to create a detailed remediation plan with steps?
```

---

## 💡 Best Practices Demonstrated

These scenarios show key best practices:

1. **Start with reconnaissance** - Always gather information before deep analysis
2. **Prioritize findings** - Critical, High, Medium, Low
3. **Provide context** - Explain WHY something is an issue
4. **Actionable recommendations** - Tell users WHAT to do
5. **Consider business impact** - Balance security with operations
6. **Document everything** - Create reports for compliance
7. **Think proactively** - Suggest monitoring and prevention
8. **Respect authorization** - Always verify you have permission

## 🎓 Learning Points

From these scenarios, network engineers learn to:

- Ask the right questions
- Interpret scan results correctly
- Prioritize remediation efforts
- Balance security with usability
- Think like an attacker
- Document findings properly
- Communicate risks effectively

---

**Remember**: These are examples for AUTHORIZED testing environments only!
