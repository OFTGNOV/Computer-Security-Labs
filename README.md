# Computer Security Labs — Master Repository & Delivery Guide

Welcome to the **Computer Security Labs** master repository. This repository contains the code, data, installation artifacts, configuration guides, and converted laboratory manuals for all seven computer security labs.

---

## 🧭 Repository Lab Navigator

| Lab Directory                                                                      | Topic & Title                                | Primary Target / Environment          | Key Tools & Dependencies                                                         | Status |
|:---------------------------------------------------------------------------------- |:-------------------------------------------- |:------------------------------------- |:-------------------------------------------------------------------------------- |:------:|
| [`Labs/Lab1/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab1/README.md) | **Digital Self-Defense (The Citadel)**       | Windows 10/11 Host                    | Sandboxie-Plus, KeePass, VeraCrypt, Privacy Badger, Python                       | ✓      |
| [`Labs/Lab2/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab2/README.md) | **Password Cracking (Win, Linux & ZIP)**     | Kali Linux, Windows 10, Ubuntu VMs    | John the Ripper, Impacket (`secretsdump`), `unshadow`, `zip2john`, `rockyou.txt` | ✓      |
| [`Labs/Lab3/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab3/README.md) | **SQL Injection (SQLi) with DVWA**           | VirtualBox / Kali Native (DVWA Low)   | Web Browser, MySQL / MariaDB, Information Schema, PHP                            | ✓      |
| [`Labs/Lab4/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab4/README.md) | **Proxychains for Anonymous Hacking**        | Kali Linux VM                         | `proxychains4`, `tor`, `whois`, `curl`, `firefox-esr`                            | ✓      |
| [`Labs/Lab5/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/README.md) | **Social Engineering & Phishing Simulation** | Kali Linux VM & Client VM (Host-Only) | Social Engineering Toolkit (`setoolkit`), Apache, Browser                        | ✓      |
| [`Labs/Lab6/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab6/README.md) | **Asymmetric Encryption using RSA**          | Host / `.venv` Python 3               | Python 3, `pycryptodome` (PKCS1_OAEP, SHA-256, PKCS1_v1.5)                       | ✓      |
| [`Labs/lab7/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/README.md) | **Vulnerability Assessment Tool Comparison** | Kali Linux VM & Metasploitable 2 VM   | OpenVAS (GVM), Nessus Essentials, Nikto, Nmap NSE (`vuln`), Wapiti               | ✓      |

---

## ⚙️ Global Dependencies & Machine Requirements

### 1. Host Machine Environment

- **Operating System**: Windows 10 or 11 (Host)

- **Virtualization Hypervisor**: [VirtualBox](https://www.virtualbox.org/) (Recommended) or VMware Workstation Player

- **Python Virtual Environment**: Initialized in `.venv/` at the repository root. Always run Python scripts using:
  
  ```powershell
  .\.venv\Scripts\python.exe <script-path>
  ```
  
  *(Packages installed: `pycryptodome`)*

### 2. Virtual Machines (VMs) Needed

To complete all offensive and defensive labs, ensure the following VMs are prepared on your hypervisor:

1. **Kali Linux VM** (Used in Labs 2, 4, 5, 7, and optionally 3):
   
   - Pre-installed with penetration testing suites.
   - Packages to install: `tor`, `proxychains4`, `python3-impacket`, `set` (SET), `openvas`/`gvm`, Nessus Essentials (`.deb`), `nikto`, `nmap`, `wapiti`.

2. **Ubuntu Linux VM (22.04 LTS)** (Used in Lab 2):
   
   - Standard user and sudo accounts (`alice`, `bob`) for `/etc/shadow` extraction.

3. **Windows 10 Target VM** (Used in Lab 2 and as client in Lab 5):
   
   - Local administrator privileges for registry SAM/SYSTEM hive extraction.

4. **Vulnerable Web App (DVWA)** (Used in Lab 3):
   
   - Can run natively on Kali via the official Kali package (`http://127.0.0.1:42001/`), on the Ubuntu 22.04 VM via Apache2 + MariaDB + PHP (`http://192.168.100.5/dvwa/`), or via Docker:
     
     ```bash
     sudo apt update && sudo apt install -y dvwa && sudo dvwa-start
     ```

5. **Metasploitable 2 VM** (Used in Lab 7):

   - Intentionally vulnerable Linux VM (`Metasploitable.vmdk`, login `msfadmin` / `msfadmin`), strictly attached to an isolated VirtualBox Host-Only or NAT Network (never Bridged).

### 3. Security Tools Catalog & Host Utilities

All tools and environment requirements are documented in the [Tools Directory Catalog](file:///d:/Dev/Projects/Computer-Security-Labs/tools/README.MD). Pre-staged installers and tool metadata are stored in [`tools/`](file:///d:/Dev/Projects/Computer-Security-Labs/tools/) (with `.msi`, `.exe`, and `.yaml` files git-ignored):

- `Sandboxie-Plus` (Process sandboxing)
- `KeePass 2` (Encrypted password vault)
- `VeraCrypt` (On-the-fly disk encryption)

---

## 📋 Comprehensive Lab-by-Lab Summary & Deliverables

### [Lab 1: Operation Digital Self-Defense](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab1/README.md)

- **Core Concept**: Defense in Depth (Moat, Sentries, Gatekeeper, Keep).
- **Execution**: Run `SandboxTest.py` inside Sandboxie `DefaultBox`, configure KeePass with 10M key transformation rounds, create and mount a 20MB VeraCrypt container (`MySecretVault.hc`).
- **Required Deliverables**:
  - One consolidated screenshot showing KeePass with vault password entry and VeraCrypt with mounted drive `Z:`.
  - Answers to the 5 discussion questions.

### [Lab 2: Password Cracking (Windows, Linux & ZIP)](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab2/README.md)

- **Core Concept**: Hashing mechanics, salts, computational cost (rounds), and offline attacks.
- **Execution**: Extract Windows SAM/SYSTEM hives (`reg save`) and dump NTLM hashes with Impacket. Unshadow Linux `/etc/passwd` and `/etc/shadow`. Create and crack ZipCrypto vs AES-256 ZIPs using John the Ripper.
- **Required Deliverables**:
  - Terminal screenshots showing hash extraction, John cracking NTLM, Linux shadow, and ZipCrypto.
  - Answers to discussion questions on salts, rainbow tables, bcrypt/yescrypt vs MD5, and Pass-the-Hash.

### [Lab 3: SQL Injection (SQLi) with DVWA](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab3/README.md)

- **Core Concept**: In-band `UNION`-based SQLi, database fingerprinting, `information_schema` enumeration, credential hash exfiltration, and PDO parameterization.
- **Execution**: Deploy DVWA on VirtualBox (Security: `Low`) and execute 7 progressive payloads to bypass `WHERE` logic (`%' or '0'='0`), fingerprint `version()` and `user()`, enumerate `information_schema.tables`, and dump `users` MD5 hashes via `concat(...,0x0a,...)`.
- **Required Deliverables** (tracked in [`lab3_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab3/Deliverables/lab3_notes_template.md)):
  - Screenshots of DVWA Security (`Low`) and each successful injection stage (Steps 1–7).
  - Extracted `users` credential table and MD5 password hashes.
  - Analysis report (`#` comments, `UNION` column/type rules) and refactored PHP PDO prepared statement code.

### [Lab 4: Using Proxychains for Anonymous Hacking](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab4/README.md)

- **Core Concept**: Network anonymization, TCP socket hooking via `LD_PRELOAD`, Tor SOCKS5 chaining, DNS leaks, identity rotation, and browser fingerprinting.
- **Execution**: Configure `/etc/proxychains4.conf` (`dynamic_chain`, `proxy_dns`, `socks5 127.0.0.1 9050`). Start Tor daemon. Verify IP spoofing with `dnsleaktest.com`, run anonymous `whois`, investigate UDP vs. TCP DNS leaks (`curl`/`nslookup`), rotate Tor circuits, and analyze browser fingerprinting on `coveryourtracks.eff.org`.
- **Required Deliverables** (tracked in [lab4_notes_template.md](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab4/Deliverables/lab4_notes_template.md)):
  - Screenshots of Proxychains config, IP comparison (direct vs. proxied), `dnsleaktest.com`, anonymous `whois`, DNS leak & Tor identity rotation checks, and EFF Cover Your Tracks fingerprint.
  - Full answers to the Phase 2 discussion prompts and all 9 lab questions in Task 6.

### [Lab 5: Social Engineering Simulation & Phishing Detection](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/README.md)

- **Core Concept**: Human psychological vectors, credential harvesting, URL/TLS inspection, phishing-resistant authentication (FIDO2).
- **Execution**: Configure SET (`setoolkit`) on Kali to clone a mock login portal on host-only network. Submit disposable credentials (`student01@example.test` / `LabOnly-Example-482!`) from client VM. Capture telemetry.
- **Required Deliverables**:
  - Lab network architecture diagram.
  - Screenshots of client visiting raw IP and SET intercepting dummy credentials.
  - Lab report containing scope confirmation, evidence analysis, and answers to the 8 evaluation questions.

### [Lab 6: Asymmetric Encryption using RSA](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab6/README.md)

- **Core Concept**: Trapdoor functions, 2048-bit RSA key pairs, `PKCS1_OAEP` randomized padding, Base64 transport encoding, SHA-256 + `pkcs1_15` digital signatures, and non-repudiation.
- **Execution**: Run `.\.venv\Scripts\python.exe Labs\Lab6\rsa_lab.py` on Windows host (`.venv`, Python 3.15.1 + `pycryptodome 4.4.0`; no VMs required) to generate 2048-bit PEM keys, encrypt/decrypt plaintext, and generate/verify SHA-256 digital signatures with tampering detection.
- **Required Deliverables** (tracked in [`lab6_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab6/Deliverables/lab6_notes_template.md)):
  - Generated keys: `private_key.pem`, `public_key.pem` (in `Labs/Lab6/`).
  - Executable script: `rsa_lab.py`.
  - Terminal screenshots showing `pycryptodome` verification, key generation & PEM headers, encryption/decryption output, and digital signature valid/tampered verification.
  - Written answers to the 3 Part 4 discussion questions.

### [Lab 7: Vulnerability Assessment Tool Comparison](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/README.md)

- **Core Concept**: Open-source vs. commercial vulnerability scanning (OpenVAS/GVM vs. Nessus Essentials), complementary web/network scanning (Nikto, Nmap NSE, Wapiti), false positives/negatives, and risk-prioritized mitigation planning.
- **Execution**: Deploy Metasploitable 2 alongside Kali Linux on an isolated VirtualBox network, run OpenVAS (`Full and Fast`) and Nessus Essentials (`Basic Network Scan`) sequentially while monitoring duration and resource usage, then run Nikto (`:80`), Nmap `--script vuln` (`CVE-2011-2523`), and Wapiti (`/mutillidae/`).
- **Required Deliverables** (tracked in [`lab7_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/Deliverables/lab7_notes_template.md)):
  - Screenshots of target discovery, OpenVAS & Nessus configuration, resource usage/timing, vulnerability results, Nikto output, Nmap NSE `vuln` output, and Wapiti scan/HTML report.
  - Comparative analysis (OpenVAS vs. Nessus), prioritized mitigation strategies, and written answers to all 4 Debriefing Discussion Points.

---

## 🚀 Quick Execution Test (Lab 6)

To test the Python virtual environment and run the Lab 6 cryptographic verification right now:

```powershell
.\.venv\Scripts\python.exe Labs\Lab6\rsa_lab.py
```
