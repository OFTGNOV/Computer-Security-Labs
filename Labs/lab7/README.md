# Lab 7: Vulnerability Assessment Tool Comparison

## 1. Overview & Context

- **Institution**: University of Technology, Jamaica — School of Computing & Information Technology (SCIT)
- **Module**: CNS4001 — Computer Security | Lab 7: Vulnerability Assessment Tool Comparison
- **Theme**: Enterprise vs. Open-Source Vulnerability Scanning, Complementary Web/Network Assessment & Risk-Prioritized Remediation
- **Primary Scanners**: **OpenVAS / Greenbone Vulnerability Management (GVM)** (open-source) vs. **Tenable Nessus Essentials** (proprietary)
- **Complementary Tools**: **Nikto** (web server scanner), **Nmap Scripting Engine (`--script vuln`)** (network/service vulnerability probes), **Wapiti** (black-box web application scanner)
- **Target Environment**: Kali Linux VM (`kali-linux-2026.3-virtualbox-amd64`) + **Metasploitable 2 VM** on an isolated Oracle VirtualBox network (Host-Only `192.168.56.0/24` or `LabNet` `192.168.100.0/24`)
- **Source Handout**: [`Lab 7_ Vulnerability Assessment Lab.docx.pdf`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/Lab%207_%20Vulnerability%20Assessment%20Lab.docx.pdf)
- **Deliverables Folder**: [`Labs/lab7/Deliverables/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/Deliverables/) ([`lab7_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/Deliverables/lab7_notes_template.md))

> [!CAUTION]
> **Ethical & Network Isolation Warning**: Vulnerability scanners send aggressive probes, fuzzing payloads, and exploit-verification checks across the network. Execute every scan **strictly** inside your isolated VirtualBox lab against your local **Metasploitable 2** VM. **Never** attach Metasploitable 2 to a **Bridged** network adapter — it contains intentional root backdoors and default credentials that would expose your LAN.

---

## 2. What We Need to Get Started

### 2.1 Virtual Machines & Hardware Sizing

| Component | Recommended Configuration | Role in Lab 7 |
| :--- | :--- | :--- |
| **Kali Linux VM** (`kali-linux-2026.3-virtualbox-amd64`) | **4–6 GB RAM**, **2–4 vCPUs**, **25+ GB free disk** | Runs OpenVAS (GVM), Nessus Essentials, `arp-scan`/`netdiscover`, Nikto, Nmap NSE, and Wapiti. |
| **Metasploitable 2 VM** (`Metasploitable.vmdk`) | **512 MB – 1 GB RAM**, **1 vCPU**, Linux / Ubuntu | Intentionally vulnerable target machine (`msfadmin` / `msfadmin`). |
| **Other VMs (Win10 / Ubuntu 22.04)** | **Keep Powered Off** | Saves ~4–5 GB of Windows host RAM. *(Also close Docker Desktop and run `wsl --shutdown` on host.)* |
| **Isolated Virtual Network** | VirtualBox **Host-Only Adapter** (`192.168.56.0/24`) *(Recommended)* or `LabNet` (`192.168.100.0/24`) | Connects Kali and Metasploitable 2 without exposing Metasploitable 2 to the LAN/internet. *(Kali requires temporary NAT internet access during Pre-Lab Setup to sync OpenVAS feeds & Nessus plugins.)* |

### 2.2 Pre-Lab Tool Installation (On Kali Linux — With Temporary Internet Access)

#### A. OpenVAS / Greenbone Vulnerability Management (GVM)
```bash
sudo apt update && sudo apt install -y openvas
sudo gvm-setup        # Downloads NVT/SCAP/CERT feeds (15–45 min) — SAVE the printed admin password!
sudo gvm-check-setup  # Confirm "It seems like your GVM-2x installation is OK."
sudo gvm-start        # Starts gvmd, ospd-openvas, and GSA web UI on https://127.0.0.1:9392
```
*(If you missed the auto-generated password during `gvm-setup`, reset it anytime with `sudo runuser -u _gvm -- gvmd --user=admin --new-password='YourLabPassword123!'`.)*

#### B. Tenable Nessus Essentials
1. Register for a free **Nessus Essentials** activation code at `https://www.tenable.com/products/nessus/nessus-essentials`.
2. Download the **Debian / Linux `amd64` `.deb`** package (`Nessus-*-debian10_amd64.deb` or latest Debian amd64 release).
3. Install and start the daemon:
   ```bash
   sudo dpkg -i ~/Downloads/Nessus-*.deb
   sudo systemctl start nessusd.service
   sudo systemctl status nessusd.service
   ```
4. Open `https://127.0.0.1:8834` in Firefox ESR, accept the self-signed certificate, select **Nessus Essentials**, enter your activation code, create a local admin account, and wait for plugins to finish compiling (15–30 minutes).

#### C. Complementary CLI Tools
```bash
sudo apt install -y arp-scan netdiscover nmap nikto wapiti htop
```

---

## 3. Learning Objectives

By the end of this lab, you will be able to:
1. **Compare OpenVAS and Nessus**: Evaluate an open-source vulnerability scanner (Greenbone/OpenVAS) against a commercial industry scanner (Tenable Nessus Essentials) across setup complexity, scan speed, system resource utilization, detection accuracy, and reporting depth.
2. **Assess a Multi-Service Target**: Discover and scan Metasploitable 2 across network, operating-system, and web layers to identify critical CVEs, backdoors, and misconfigurations.
3. **Correlate Complementary Tools**: Combine general vulnerability scanners with targeted tools (**Nikto**, **Nmap NSE `--script vuln`**, and **Wapiti**) to reduce blind spots and validate findings.
4. **Develop Prioritized Mitigation Strategies**: Translate raw scan outputs into risk-ranked remediation actions (patching, service removal, secure configuration, and secure coding).

---

## 4. Architecture & Assessment Workflow

```mermaid
flowchart TD
    subgraph Kali["Kali Linux VM (Attacker / Scanner — 4–6 GB RAM)"]
        Disc["Step 1: Host Discovery\narp-scan / netdiscover"]
        OV["Activity 1A: OpenVAS / GSA\nhttps://127.0.0.1:9392\n(Full and Fast)"]
        Nes["Activity 1B: Nessus Essentials\nhttps://127.0.0.1:8834\n(Basic Network Scan)"]
        Nik["Activity 2.1: Nikto\nWeb Server Scan (:80)"]
        Nmp["Activity 2.2: Nmap NSE\nnmap --script vuln"]
        Wap["Activity 2.3: Wapiti\nWeb App Scan (/mutillidae/)"]
        Mon["Resource Monitor\nhtop / free -h / Timestamps"]
    end

    subgraph Net["Isolated VirtualBox Network (Host-Only 192.168.56.0/24)"]
        Disc --> Target
        OV -->|"Sequential Scan 1"| Target
        Nes -->|"Sequential Scan 2"| Target
        Nik -->|"HTTP Probes"| Target
        Nmp -->|"TCP + NSE Probes"| Target
        Wap -->|"XSS / SQLi / LFI Fuzzing"| Target
    end

    subgraph Target["Metasploitable 2 VM (Vulnerable Target)"]
        Svc1["Network Services\nvsftpd 2.3.4 (:21), OpenSSH 4.7 (:22),\nSamba (:139/445), UnrealIRCd (:6667),\ndistccd (:3632), Ingreslock (:1524)"]
        Svc2["Web Stack (:80)\nApache 2.2.8 + PHP 5.2.4\nMutillidae / DVWA / phpMyAdmin"]
    end

    Target --> Report["Deliverables & Lab 7 Report\nComparison Matrix + Mitigation Plan + 4 Debrief Answers"]
```

---

## 5. Step-by-Step Completion Guide

### Step 0: Isolate Network & Snapshot Both VMs
1. After OpenVAS feeds show **`Current`** and Nessus plugins are 100% compiled, power off Kali, attach **both** Kali Linux and Metasploitable 2 to the same isolated **Host-Only Adapter** (`192.168.56.0/24`), and disable any unnecessary Bridged/NAT adapters on Metasploitable 2.
2. Take a clean VirtualBox snapshot (**`Pre-Lab7-Clean`**) of both VMs before scanning.

### Lab Activity 1: OpenVAS vs. Nessus Scanning

#### Step 1: Identify Metasploitable 2 IP & Configure Targets
```bash
# Confirm Kali interface and subnet
ip -br -4 addr

# Discover Metasploitable 2 on the isolated subnet
sudo arp-scan --interface=eth0 --localnet
# Alternative:
sudo netdiscover -i eth0 -r 192.168.56.0/24

# Verify reachability
ping -c 3 <Metasploitable_IP>
```
- **OpenVAS (`https://127.0.0.1:9392`)**:
  - Stop Nessus first (`sudo systemctl stop nessusd.service`) and start OpenVAS (`sudo gvm-start`).
  - Go to **Configuration → Targets → New Target**: Name `Metasploitable2`, Hosts `<Metasploitable_IP>`, Save.
  - Go to **Scans → Tasks → New Task**: Name `Lab7-Metasploitable2-OpenVAS`, Scan Targets `Metasploitable2`, Scan Config **`Full and Fast`**, Save.
- **Nessus (`https://127.0.0.1:8834`)**:
  - After OpenVAS finishes, stop OpenVAS (`sudo gvm-stop`) and start Nessus (`sudo systemctl start nessusd.service`).
  - Go to **My Scans → New Scan → Basic Network Scan**: Name `Lab7-Metasploitable2-Nessus`, Targets `<Metasploitable_IP>`, Save.

#### Step 2: Execute Scans Sequentially & Record Performance Metrics
- Launch each scan individually. In a second Kali terminal, observe resource usage (`htop` and `free -h`) and record **Start Time**, **End Time**, **Time-to-Completion**, **Peak CPU %**, and **Peak RAM** in [`lab7_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/Deliverables/lab7_notes_template.md).

#### Step 3: Analyze & Compare Results
- **OpenVAS**: Open the completed report → **Results** tab. Review CVEs, CVSS severity levels (`High` / `Medium` / `Low`), and remediation guidance (e.g., unpatched Samba `CVE-2007-2447`, `vsftpd` backdoor `CVE-2011-2523`, Ingreslock bind shell, UnrealIRCd backdoor, weak TLS/SSH).
- **Nessus**: Open the completed scan → **Vulnerabilities** tab. Inspect Critical/High/Medium findings (e.g., weak SSH configurations, PHP-CGI argument injection `CVE-2012-1823`, unsupported Ubuntu 8.04 OS, backdoored services, VNC/PostgreSQL default passwords).

### Lab Activity 2: Complementary Vulnerability Tools

#### 1. Nikto (Web Server Assessment)
```bash
nikto -h http://<Metasploitable_IP> | tee ~/lab7_nikto.txt
```
- Inspect findings: outdated Apache `2.2.8`, outdated PHP `5.2.4`, missing security headers, HTTP `TRACE` method, and exposed paths (`/phpinfo.php`, `/test/`, `/twiki/`, `/mutillidae/`, `/dvwa/`, `/phpMyAdmin/`).

#### 2. Nmap Vulnerability Scripts (`--script vuln`)
```bash
# Handout command (with -sV recommended for fuller version context and saved log)
nmap -sV --script vuln <Metasploitable_IP> -oN ~/lab7_nmap_vuln.txt

# Focused verification for the handout's vsftpd backdoor example (CVE-2011-2523)
nmap -sV -p 21 --script ftp-vsftpd-backdoor <Metasploitable_IP>
```

#### 3. Wapiti (Web Application Scanning)
First verify Mutillidae loads cleanly (`curl -sI http://<Metasploitable_IP>/mutillidae/`). Then run:
```bash
wapiti -u http://<Metasploitable_IP>/mutillidae/
```
*(If the full Mutillidae crawl takes too long, you may add a clean time cap such as `--max-scan-time 10` and open the generated HTML report from `~/.wapiti/generated_report/` in Firefox ESR to inspect XSS, SQLi, and File Inclusion findings.)*

---

## 6. Debriefing Discussion Points & Reference Answers

1. **Why might OpenVAS and Nessus report different vulnerabilities for the same target?**
   - **Feed & Plugin Coverage**: OpenVAS relies on Greenbone's open-source Community NVT feed (~100k+ tests), whereas Nessus uses Tenable's proprietary NASL plugin library (~200k+ plugins) with faster commercial coverage and specialized checks.
   - **Detection Methodology & Grouping**: One scanner may verify an exploit safely via active banner/protocol probing while the other relies on version inference; Nessus also separates or aggregates sub-CVEs differently (e.g., individual SSL/SSH cipher plugins vs. combined OpenVAS findings).
   - **Default Scan Policy Differences**: OpenVAS's `Full and Fast` and Nessus's `Basic Network Scan` use different default port lists, timeouts, web-crawler depths, and safe-check thresholds.
   - **Scoring Models**: OpenVAS reports CVSS severity buckets (`High/Medium/Low`), while Nessus maps findings to `Critical/High/Medium/Low/Info` (and VPR in commercial tiers).

2. **How do false positives/negatives impact vulnerability management?**
   - **False Positives** (reporting a flaw that does not actually exist) cause **alert fatigue**, waste engineering time investigating non-issues, risk unnecessary downtime from unneeded emergency patches, and erode developer trust in security teams.
   - **False Negatives** (failing to detect a real vulnerability) leave **exploitable blind spots** exposed to attackers, create a false sense of security, and lead to compliance audit failures or breaches.
   - Organizations mitigate both through **credentialed scanning**, **multi-tool correlation**, and **manual analyst verification** before opening remediation tickets.

3. **What are the limitations of automated scanning tools?**
   - Cannot reliably detect **business-logic flaws**, complex authorization bypasses (IDORs), multi-step attack chains, or **zero-day vulnerabilities** lacking signatures.
   - **Uncredentialed scans** lack visibility into local OS patch levels, backported security fixes, and host-level misconfigurations.
   - Automated web scanners struggle with authenticated workflows, MFA, CAPTCHAs, and heavy JavaScript SPAs.
   - Aggressive scans generate noisy IDS/WAF alerts, can be rate-limited or blocked, and may destabilize legacy services; scans also represent only a **point-in-time snapshot**.

4. **How can organizations balance cost and functionality when choosing tools?**
   - Adopt a **risk-tiered hybrid tooling strategy**: deploy commercial scanners (Nessus / Tenable / Qualys) on crown-jewel production systems, internet-facing perimeters, and compliance-audited assets (PCI-DSS, SOC 2, ISO 27001) where SLA support, low false-positive rates, and SIEM/ticketing integrations justify licensing costs.
   - Supplement with **open-source tools** (OpenVAS, Nmap, Nikto, OWASP ZAP/Wapiti) in development, staging, CI/CD pipelines, and targeted assessments.
   - Evaluate **Total Cost of Ownership (TCO)**: open-source tools have \$0 license fees but incur engineering labor for maintenance, feed updates, tuning, and manual triage.

---

## 7. Required Deliverables Checklist

Save all screenshots and logs in [`Labs/lab7/Deliverables/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/Deliverables/) and track all observed metrics in [`lab7_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/lab7/Deliverables/lab7_notes_template.md):

- [ ] `01_lab_network_and_target_discovery.png` — Isolated network verification & Metasploitable 2 IP discovery (`arp-scan`/`netdiscover`).
- [ ] `02_openvas_setup_and_task_config.png` — OpenVAS GSA (`:9392`) target & **Full and Fast** task configuration.
- [ ] `03_openvas_scan_running_and_resources.png` — OpenVAS active scan + Kali `htop`/`free -h` resource utilization.
- [ ] `04_openvas_results_and_remediation.png` — OpenVAS **Results** tab (CVEs, severities, Samba/`vsftpd`, remediation advice).
- [ ] `05_nessus_scan_config_and_resources.png` — Nessus (`:8834`) **Basic Network Scan** configuration/run + Kali resource monitoring.
- [ ] `06_nessus_vulnerabilities_results.png` — Nessus **Vulnerabilities** tab (severity summary, weak SSH, PHP-CGI, critical findings).
- [ ] `07_nikto_web_assessment.png` — `nikto -h http://<Metasploitable_IP>` web server assessment results.
- [ ] `08_nmap_vuln_scripts.png` — `nmap --script vuln` output highlighting `vsftpd` backdoor (`CVE-2011-2523`) and other findings.
- [ ] `09_wapiti_mutillidae_scan_and_report.png` — `wapiti -u http://<Metasploitable_IP>/mutillidae/` scan & HTML report (XSS, SQLi, File Inclusion).
- [ ] **Lab 7 Report (`Lab 7 Report - 2301563`)**: OpenVAS vs. Nessus performance & findings comparison, complementary tool analysis, prioritized mitigation strategies, and answers to all 4 Debriefing Discussion Points.
