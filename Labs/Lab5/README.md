# Lab 5: Social Engineering Simulation and Phishing Detection

## 1. Overview & Context

- **Course / Module**: CNS4001 — Computer Security | Lab 5: Social Engineering Simulation and Phishing Detection
- **Purpose**: Demonstrate how a deceptive login page can collect submitted information in an authorized lab, then examine the evidence and defenses.
- **Estimated Duration**: 90–120 minutes
- **Primary Tool**: Social Engineering Toolkit (`setoolkit` / SET) on Kali Linux
- **Target / Client VMs**: Kali Linux VM (`kali-linux-2026.3-virtualbox-amd64`) + Client VM (Windows 10 VM or Ubuntu 22.04 LTS VM)
- **Virtualization & Network**: Oracle VirtualBox (`D:\VMs\VirtualBox`) on an isolated **Host-Only** or **Internal** virtual network
- **Source Handout**: [`Lab_5_Social_Engineering_Revised.pdf`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Lab_5_Social_Engineering_Revised.pdf)
- **Deliverables Folder**: [`Labs/Lab5/Deliverables/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Deliverables/) ([`lab5_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Deliverables/lab5_notes_template.md))

---

## 2. Authorization, Boundaries & Scope (15% of Grade)

> [!CAUTION]
> **Mandatory Lab Boundaries (Read Before Starting)**
> Perform this exercise **only** within the instructor-approved lab:
> 1. Use **only** the supplied training website and your assigned virtual machines.
> 2. Use **fictional names and dummy credentials only** (`student01@example.test` / `LabOnly-Example-482!`). **Never** enter an existing or real password.
> 3. **Do not** clone public websites or university/workplace login portals (and do **not** use SET's built-in Google/Twitter/public templates).
> 4. **Do not** send messages to real employees, students, or external recipients. Never use public email services (Gmail, Outlook, Yahoo).
> 5. **Do not** expose the simulated login page to the internet.
> 6. **Preserve logs.** Do not attempt to conceal activity or bypass security controls.
> 7. **Incident Rule**: Stop immediately and notify the instructor if real credentials are entered accidentally or an unintended person/system becomes involved.

Your final report must include an explicit **Scope Statement** confirming the permitted systems (Kali VM, Client VM, instructor-provided or local mock training website), participants (only you in your isolated lab), and exercise period (date and start/end timestamps).

---

## 3. Materials, Environment & Pre-Flight Preparation (20% of Grade)

### 3.1 Required Components (Mapped to Your Existing VirtualBox Setup)

| Component | Your Setup / VM | Role in Lab 5 |
| :--- | :--- | :--- |
| **Hypervisor** | Oracle VirtualBox (`D:\VMs\VirtualBox`) | Runs VMs in an isolated virtual network. *(Close Docker Desktop and run `wsl --shutdown` before booting VMs to free host RAM.)* |
| **Attacker VM** | **Kali Linux VM** (`kali-linux-2026.3-virtualbox-amd64`) | Runs Social Engineering Toolkit (`setoolkit`) credential harvester on port 80. |
| **Client VM** | **Windows 10 VM** or **Ubuntu 22.04 LTS VM** | Represents the target user's workstation with a web browser (Firefox / Edge / Chrome). |
| **Isolated Network** | VirtualBox **Host-Only** (`vboxnet0` / `192.168.56.0/24`) or **Internal Network** | Keeps all simulated phishing traffic completely off the internet and host LAN. |
| **Mock Login Website** | **Instructor-provided training website** *(see fallback note below)* | Fictional-organization login page cloned by SET for the simulation. |
| **Mail Sandbox** | Instructor local mail sandbox **or** plain `.txt` file | Used to inspect the sample phishing message without touching real mail servers. |

### 3.2 Important Note on Network Isolation vs. Labs 2–4 (`LabNet`)

In Labs 2–4, your VMs used `LabNet` (`NAT Network`, `192.168.100.0/24`), which routes outbound traffic to the internet. **Lab 5 explicitly requires an isolated network** and instructs you to:
> *"Connect the VMs to the assigned isolated virtual network. Disable unnecessary network adapters after installing required software."*

Follow this two-step approach:
1. **While still connected to `LabNet` (internet access)**, verify or install `set` on Kali:
   ```bash
   sudo apt update && sudo apt install -y set
   which setoolkit
   ```
2. **Isolate both VMs before running the lab**:
   - Shut down both VMs (or open **Settings → Network** in VirtualBox).
   - Change **Adapter 1** on **Kali Linux** and **Client VM** (Windows 10 or Ubuntu) to **Host-Only Adapter** (e.g., `VirtualBox Host-Only Ethernet Adapter`, DHCP enabled on `192.168.56.0/24`) or **Internal Network** (e.g., `Lab5Isolated` — note that Internal Network requires static IPs or VirtualBox DHCP server configured via `VBoxManage dhcpserver`). **Host-Only Adapter** is usually easiest in VirtualBox because it includes a built-in DHCP server out of the box and has no internet gateway.
   - Ensure **Adapter 2 / NAT / Bridged** adapters are **disabled/unchecked** so neither VM has internet exposure during the simulation.

### 3.3 Note on the Training Website

- **If your instructor provided a training website URL / VM / container**: Use that exact address (e.g., `http://192.168.56.x/...`).
- **If you are practicing standalone and no external mock training site is hosted**: Do **not** clone any real website! Run the included zero-dependency mock portal script [`apex_portal.py`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/mock_portal/apex_portal.py) on your **Ubuntu 22.04 VM** (`python3 apex_portal.py 8080`). It serves a purely local, fictional **"Apex Training Portal"** login form with zero external dependencies and logs `GET`/`POST` timestamps for Section 7 evidence.

---

## 4. Architecture & Workflow

```mermaid
flowchart LR
    subgraph Attacker["Kali Linux VM (Isolated Host-Only Network)"]
        SET["Social Engineering Toolkit<br/>(setoolkit - Site Cloner)"] -->|Clones Mock Portal| Harvest["Credential Harvester<br/>HTTP Listener (:80)"]
    end

    subgraph TargetOrig["Training Portal (Mock Site)"]
        Orig["Instructor-Provided<br/>Mock Login Website"] -.->|Cloned HTML/Form| SET
    end

    subgraph Client["Client VM (Windows 10 / Ubuntu)"]
        Msg["Simulated Message<br/>(Sandbox or .txt)"] -->|Inspect Link & Checks| Browser["Browser Visits<br/>http://<KALI_IP>/"]
        Browser -->|1. GET / Page Visit<br/>2. POST Dummy Creds| Harvest
    end

    subgraph Evidence["Section 7: Evidence & Defense"]
        Harvest --> Logs["SET Terminal Hit +<br/>Logs & Timestamps"]
        Browser --> DevTools["Address Bar + Browser<br/>Warning / DevTools"]
        Logs --> Report["Lab 5 Report:<br/>Evidence + 8 Answers + Cleanup"]
        DevTools --> Report
    end
```

---

## 5. Step-by-Step Completion Guide

### Step 1: Establish & Verify the Lab Environment (Section 3)

1. **Boot both VMs** (Kali Linux + Client VM) on the isolated Host-Only / Internal network.
2. **Take a clean snapshot of each VM** in VirtualBox (**Machine → Take Snapshot…**, e.g., `Pre-Lab5-Clean`) **before** starting the simulation.
3. **Record all required baseline metadata** in [`lab5_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Deliverables/lab5_notes_template.md):
   - **Kali VM IP Address**:
     ```bash
     ip -br -4 addr
     date
     dpkg -s set | grep Version
     ```
   - **Client VM IP Address**:
     ```powershell
     # Windows 10 Client VM:
     ipconfig
     ```
     ```bash
     # Ubuntu Client VM:
     ip -br -4 addr
     ```
   - **Original Training Website URL**: Record the exact URL supplied by your instructor (or your local mock training site URL).
   - **SET Version** and **Exercise Date & Start Time**.
4. **Verify connectivity & scope**:
   - From the Client VM, ping the Kali VM (`ping <KALI_IP>`) to verify isolated network reachability.
   - Open the browser on the **Client VM** and confirm it can load the **original training website**.
   - 📸 **Screenshot Checkpoint 1 (`01_env_and_original_site.png`)**: Capture the Client VM displaying the **original** training website (address bar visible) alongside/after verifying Kali & Client IPs.
5. **Checkpoint**: **Do not continue** until the original training page is accessible and the isolated network configuration has been verified.

---

### Step 2: Prepare the Simulated Login Page with SET (Section 4)

1. Open a terminal on **Kali Linux** and start the Social Engineering Toolkit:
   ```bash
   sudo setoolkit
   ```
   *(Enter your `kali` sudo password if prompted; accept the terms of service `y` if shown on first launch.)*
2. Navigate the SET menu by **label** (menu numbers can vary across SET versions):
   - Select **Social-Engineering Attacks** *(typically `1`)*
   - Select **Website Attack Vectors** *(typically `2`)*
   - Select **Credential Harvester Attack Method** *(typically `3`)*
   - Select **Site Cloner** *(typically `2`)*
3. Configure the Site Cloner prompts:
   - **IP address for the POST back in Harvester/Tabnabbing**: Enter your **Kali VM's isolated lab IP** (e.g., `192.168.56.101`).
   - **Enter the url to clone**: Enter the exact address of the **instructor-provided training website**.
4. **Record SET's displayed server address and any warnings or errors** (e.g., whether Apache or SET's built-in Python server is handling port 80, SSL/certificate warnings, or bind errors).
   - 📸 **Screenshot Checkpoint 2 (`02_kali_set_listener_ready.png`)**: Capture the Kali terminal showing SET configured and listening on port 80 (before submission, or include in your setup notes).
5. **Checkpoint (Client Reachability Check)**:
   - From the **Client VM**, open the exact address confirmed by SET or the instructor (typically `http://<KALI_IP>/`).
   - **Do not assume that a `/login` path exists**—open the root URL confirmed by the tool unless instructed otherwise.
   - *If the page does not load*: Check network adapter settings, Kali/Client IP addresses, whether port 80 is listening (`sudo ss -tulpn | grep :80`), and firewall configuration. **Record unresolved errors rather than changing security settings without guidance** (a well-documented blocked simulation can still earn full credit!).

---

### Step 3: Examine the Simulated Phishing Message (Section 5)

Use the handout's sample phishing message **only** inside an instructor-approved local mail sandbox, or save it as a plain text file (`phishing_sample.txt`) if no sandbox is available. **Never** use public email services.

```text
Subject: Training Portal Account Review

Hello Test User,

Please review your fictional training account using the link below:

[Instructor-approved local lab URL]

Training Support
```

Complete these 4 examination tasks and record them in your notes:
1. **Identify claims of authority or requests for action**:
   - *Authority*: `"Training Support"` sign-off and `"Training Portal Account Review"` subject line imply an official administrative/IT review.
   - *Request for Action*: `"Please review your fictional training account using the link below"` pushes the recipient to click an embedded link immediately rather than navigating independently.
2. **Compare the link destination with the original training website**:
   - Compare the raw URL in the message (`http://<KALI_IP>/`) against the legitimate original training website URL (different host/IP, no valid institutional domain, plain `http://` instead of `https://` where applicable).
3. **Record at least three checks a recipient could perform before submitting information**:
   - **Check 1 — Inspect the actual hyperlink destination**: Hover over the link (or inspect message source) to verify the exact scheme (`http` vs `https`), hostname/IP, and domain spelling rather than trusting anchor text.
   - **Check 2 — Inspect sender identity & authentication headers**: Check the full `From` address, `Return-Path`, `Reply-To`, and email authentication results (`SPF`, `DKIM`, `DMARC`) for mismatches or unauthenticated senders.
   - **Check 3 — Navigate independently (out-of-band verification)**: Close the message and open the legitimate portal via a known trusted bookmark or manually typed official URL, or verify the notice through an official IT helpdesk channel.
   - *(Bonus Check 4 — Password manager autofill check: A password manager bound to the legitimate origin will refuse to autofill on a mismatched IP/domain.)*
4. **If using a local mail sandbox**, send the message **only** to your assigned dummy mailbox.

---

### Step 4: Perform One Controlled Submission (Section 6)

> [!TIP]
> **Optional Pro Step for Evidence Quality (Section 7 & Optional Extension)**: Before opening the simulated page on the Client VM, press `F12` in the browser to open **Developer Tools → Network**, and check **Preserve log**. This automatically records exact timestamps and distinguishes the `GET /` (page visit) from the `POST` (form submission)!

1. On the **Client VM**, open the simulated login page (`http://<KALI_IP>/`).
2. Inspect the browser **address bar** and any **browser warnings** (such as `"Not Secure"` for plain HTTP).
   - 📸 **Screenshot Checkpoint 3 (`03_client_simulated_page_and_url.png`)**: Capture the simulated login page on the Client VM **clearly showing the full address bar** (`http://<KALI_IP>/`) and any browser security warning.
3. Enter the exact designated disposable values **once**:
   - **Username**: `student01@example.test`
   - **Password**: `LabOnly-Example-482!`
4. Click **Submit / Log In** **once**.
5. Switch to the **Kali Linux** terminal and observe SET's output.
   - 📸 **Screenshot Checkpoint 4 (`04_kali_set_captured_dummy_creds.png`)**: Capture SET's output showing **only** the dummy values (`student01@example.test` and `LabOnly-Example-482!`) plus timestamp/terminal context.
6. Record all 5 required observations in [`lab5_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Deliverables/lab5_notes_template.md):
   - Whether the page loaded
   - Whether the submitted dummy values appeared in SET
   - Any browser warning observed
   - What happened after submission (e.g., page stayed/reloaded, error, or redirected — *do not assume redirection will happen or hide deception*)
   - Any errors or unexpected behavior

> [!IMPORTANT]
> **Critical Interpretation Rule**: A captured form submission demonstrates that the receiving server obtained the entered values. It does **not** demonstrate successful access to a real account.

---

### Step 5: Collect and Analyze Evidence (Section 7 — BEFORE Stopping/Restoring VMs!)

Preserve all evidence **before** stopping SET or reverting VM snapshots:

1. **Network Diagram**: Create/include a simple network diagram showing the isolated virtual network, Kali VM (IP), Client VM (IP), and training website (you can export or adapt the Mermaid diagram in Section 4 with your real recorded IPs).
2. **Simulated Page Screenshot**: `03_client_simulated_page_and_url.png` (showing page + address bar).
3. **SET Capture Screenshot**: `04_kali_set_captured_dummy_creds.png` (containing **only** dummy values).
4. **Timestamps & Server/Browser Logs**:
   - Record exact wall-clock timestamps for: (a) initial page visit (`GET`), and (b) dummy credential submission (`POST`).
   - Save any SET report/log files generated on Kali (check `/root/.set/reports/` or `/var/www/html/harvester_*.txt` depending on SET configuration, and `sudo journalctl -u apache2` if Apache was used) and browser DevTools/history timestamps on the Client VM:
     ```bash
     sudo ls -la /root/.set/ /root/.set/reports/ /var/www/html/ 2>/dev/null
     ```
   - 📸 **Screenshot Checkpoint 5 (`05_timestamps_and_logs_evidence.png`)**: Capture the browser Network tab (`GET` vs `POST` with timestamps) and/or Kali server log + `date` timestamp output.
5. **Failed or Blocked Steps**: Document any failed or blocked step clearly (do not attempt to evade blocking controls).
6. **Evidence-to-Conclusion Mapping**: Explain explicitly which artifact proves which claim—for example:
   - Browser history / HTTP `GET /` log proves only a **page visit**, **not** a form submission.
   - HTTP `POST` log + SET terminal output displaying `student01@example.test` / `LabOnly-Example-482!` proves a **controlled form submission** occurred and the listener received the form fields.
   - Neither proves **real account compromise**, because no real credential or backend authentication session was tested.

---

### Step 6: Cleanup and Debrief (Section 9)

Execute these cleanup steps **in order** after copying all screenshots and logs out to your host (`Labs/Lab5/Deliverables/`):

1. **Stop the simulated server**: Press `Ctrl + C` in the SET terminal on Kali. Verify port 80 is no longer listening:
   ```bash
   sudo ss -tulpn | grep :80
   ```
   *(If SET started Apache in the background, stop it cleanly with `sudo systemctl stop apache2`.)*
2. **Save required evidence** in [`Labs/Lab5/Deliverables/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Deliverables/).
3. **Confirm dummy-data-only compliance**: Review every screenshot and log file to verify **only** `student01@example.test` and `LabOnly-Example-482!` appear.
4. **Close the lab browser and mail sessions** on the Client VM.
5. **Do not delete system logs or clear history** to conceal the exercise.
6. **Restore disposable VM snapshots** (`Pre-Lab5-Clean`) **after** preserving your submission files on the host.
7. **Discuss results with the instructor** (debrief).

---

## 6. Section 8 Evaluation Questions & Reference Answers (20% of Grade)

### 1. Which message and webpage features could alert a recipient?
- **Message features**: Generic greeting (`"Hello Test User"`), broad/vague authority claim (`"Training Support"` without verifiable context), action urgency (`"Please review your fictional training account using the link below"`), mismatched sender address/domain or failed email authentication (`SPF`/`DKIM`/`DMARC`), and an unexpected hyperlink pointing to an unfamiliar host or raw IP.
- **Webpage features**: Mismatched domain or raw IP address in the address bar (`http://192.168.56.x/`), missing `HTTPS` / `"Not Secure"` browser warning, broken or missing secondary navigation links/favicons, and refusal of a browser/password manager to autofill saved credentials.

### 2. Which observable events could help an analyst detect the activity?
- **Email gateway logs**: Inbound email from an unverified/spoofed domain, SPF/DKIM/DMARC failures, or URLs pointing to raw IPs / newly observed hosts.
- **DNS & Web Proxy / Firewall logs**: Client HTTP `GET` followed shortly by HTTP `POST` to a raw IP address or non-standard internal/external host on port 80 (`cs-method=POST` without prior legitimate domain lookup).
- **Network / Host telemetry**: Unusual listener bound on port 80 (`setoolkit` / Python / Apache) on a non-server workstation, or browser telemetry recording form submission over cleartext HTTP.

### 3. Why should users avoid entering credentials after following an unexpected message link?
- Links in unsolicited messages can direct users to attacker-controlled lookalike pages or Adversary-in-the-Middle (AiTM) reverse proxies that replicate visual branding pixel-for-pixel. Typing credentials on a link-followed page bypasses the user's trust anchor; instead, users should navigate manually via a verified bookmark or known official URL.

### 4. How could email filtering, reporting tools, password managers, and authentication controls reduce risk?
- **Email filtering (SEG)**: Blocks or quarantines suspicious messages before delivery using sender reputation, SPF/DKIM/DMARC alignment, and URL sandboxing.
- **Reporting tools**: One-click "Report Phish" buttons alert the SOC quickly so malicious URLs can be blocked and targeted messages purged from other mailboxes.
- **Password managers**: Enforce strict origin/domain matching before autofilling; a password manager will refuse to autofill saved credentials for `portal.example.edu` on `http://192.168.56.x/`.
- **Authentication controls**: MFA, conditional access, and risk-based sign-in policies block or challenge unauthorized logins even if a password is leaked.

### 5. What is the difference between ordinary MFA and phishing-resistant authentication?
- **Ordinary MFA (SMS OTP, TOTP authenticator codes, basic push approvals)**: Vulnerable to real-time relay / Adversary-in-the-Middle (AiTM) phishing proxies, because the attacker's proxy can prompt the victim for the OTP or trigger a push and replay it immediately to the real service.
- **Phishing-resistant authentication (FIDO2 / WebAuthn / Passkeys / hardware security keys / certificate-based smart cards)**: Cryptographically binds the signed authentication challenge to the **exact TLS origin (domain)** verified by the browser. Even if a user is tricked onto a lookalike URL or raw IP, the browser will not generate a valid signature for the legitimate domain.

### 6. Why does collecting a password not necessarily mean that an attacker can access an account?
- Access may still be blocked by **MFA** (second factor not possessed by the attacker), **Conditional Access / Zero Trust policies** (device compliance, trusted IP/geo restrictions, impossible-travel detection), **account lockout / rate limiting**, **disabled/dormant accounts**, or the submission containing **invalid/dummy data** (as in this lab).

### 7. What authorization, privacy, evidence-handling, and debriefing requirements should apply to a professional simulation?
- **Authorization**: Written Rules of Engagement (RoE) approved by executive/IT leadership defining exact scope, approved domains/senders, test window, and emergency stop contacts.
- **Privacy**: Never store real user passwords in cleartext; record only minimal non-sensitive metrics (click/submit event timestamps) and mask/discard any accidentally entered data immediately.
- **Evidence handling**: Preserve tamper-evident, timestamped logs with strict access control, chain-of-custody, and defined retention/destruction schedules.
- **Debriefing**: Prompt, constructive, non-punitive feedback and targeted security awareness training for participants, plus technical remediation briefings for SOC/IT teams.

### 8. What does this simplified exercise fail to represent about real phishing incidents?
- **No TLS/Lookalike Domain Evasion**: Real campaigns use lookalike domains with valid Let's Encrypt TLS certificates, URL shorteners, or compromised legitimate infrastructure rather than plain HTTP on a raw IP.
- **No AiTM Session Hijacking**: Modern phishing kits (e.g., Evilginx) proxy traffic live to capture MFA tokens and authenticated session cookies, unlike SET's static form clone.
- **No Rich OSINT / Pretexting or Multi-Channel Vectors**: Real attacks tailor pretexts via OSINT and span email, SMS (smishing), voice (vishing), QR codes (quishing), and collaboration apps (Teams/Slack).
- **No Enterprise Security Stack Interaction**: A simplified lab lacks production SEGs, EDR, DNS filtering, CASB/proxy blocking, and user reporting workflows.

---

## 7. Optional Extension: Defender Investigation

Use your preserved evidence to answer all 5 extension tasks:

1. **Timeline of Page Visit & Dummy Submission** *(replace example timestamps with your exact observed times)*:
   | Timestamp | Source | Event | Meaning |
   | :--- | :--- | :--- | :--- |
   | `T+00:00` | Mail Sandbox / `.txt` | Phishing message inspected (`Training Portal Account Review`) | Lure delivery / inspection |
   | `T+01:10` | Client Browser / HTTP Server | `GET / HTTP/1.1` from `<CLIENT_IP>` to `http://<KALI_IP>/` (`200 OK`) | Page visit only |
   | `T+01:45` | Client Browser DevTools + SET | `POST /` from `<CLIENT_IP>` submitting `student01@example.test` & `LabOnly-Example-482!` | Controlled credential submission |
   | `T+02:15` | Kali Terminal | SET terminated (`Ctrl+C`), logs preserved, snapshots restored | Containment & cleanup |

2. **Observations Indicating a Visit vs. a Submission**:
   - **Page Visit**: Browser navigation history entry, HTTP `GET /` (plus asset `GET` requests for CSS/images) returning `200 OK`, with no form payload.
   - **Form Submission**: HTTP `POST` request carrying URL-encoded form parameters (`application/x-www-form-urlencoded`) paired with SET's `"WE GOT A HIT!"` / harvester log output capturing the submitted key-value pairs.

3. **Proposed Detection Rule / Alert & Possible False Positives**:
   - **Rule Idea (Proxy / Firewall / SIEM)**: Alert when an internal client sends an **HTTP `POST`** request over **cleartext port 80** directly to a **raw IP address** (no hostname / `Host` header is an IPv4 literal) containing login-related paths or form field keywords (`username`, `email`, `password`).
   - **Possible False Positives**: Legacy internal network appliances (routers, printers, lab management UIs, IP-based admin panels) that authenticate over raw IP addresses on internal subnets. Mitigate by allowlisting known management IPs/subnets.

4. **One Improvement to the Lab's Monitoring**:
   - Synchronize clocks across all VMs (NTP/VirtualBox time sync) and forward Client browser/proxy telemetry and Kali web server access logs to a central syslog/SIEM collector so `GET`/`POST` timestamps correlate automatically even if one VM is reverted.

5. **Additional Evidence Needed to Establish Account Misuse**:
   - A captured credential alone does **not** prove misuse. Establishing account misuse requires **legitimate Identity Provider (IdP) / target application authentication logs** showing:
     1. A **successful login** (or attempted login) using that account **after** the phishing submission timestamp,
     2. Originating from an **unfamiliar/attacker IP, ASN, or device fingerprint**,
     3. Associated **MFA challenge/approval** or **session token issuance**, and
     4. **Post-authentication audit logs** (e.g., mailbox rule creation, password/MFA reset, or data access).

---

## 8. Submission Checklist & Marking Rubric (Section 10)

### Marking Breakdown
| Assessment Area | Weight |
| :--- | :---: |
| Authorization and correct lab boundaries | **15%** |
| Environment setup and network explanation | **20%** |
| Controlled execution and accurate observations | **20%** |
| Evidence collection and interpretation | **20%** |
| Defensive analysis and reflection | **20%** |
| Cleanup and report clarity | **5%** |
| **Total** | **100%** |

> [!NOTE]
> Per the lab specification: *"A blocked or unsuccessful simulation can receive full credit when the setup, evidence, diagnosis, and explanation meet the assessment criteria."*

### Deliverables Checklist (Save in [`Labs/Lab5/Deliverables/`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Deliverables/))
- [ ] Completed notes & report draft using [`lab5_notes_template.md`](file:///d:/Dev/Projects/Computer-Security-Labs/Labs/Lab5/Deliverables/lab5_notes_template.md) (Scope statement, environment metadata, observations, evidence mapping, 8 answers, cleanup confirmation, optional extension).
- [ ] Simple **Network Architecture Diagram** showing Kali VM, Client VM, isolated network, and training website with actual IPs.
- [ ] `01_env_and_original_site.png` — Client VM successfully opening the **original** training website (Section 3 checkpoint).
- [ ] `02_kali_set_listener_ready.png` — Kali terminal showing `setoolkit` Site Cloner started with target URL and listening IP (Section 4).
- [ ] `03_client_simulated_page_and_url.png` — Client VM displaying the **simulated** login page with the **address bar** clearly visible (Section 6 / 7).
- [ ] `04_kali_set_captured_dummy_creds.png` — SET output showing **only** the captured dummy credentials (`student01@example.test` / `LabOnly-Example-482!`) (Section 6 / 7).
- [ ] `05_timestamps_and_logs_evidence.png` — Relevant timestamps + browser DevTools `Network` tab (`GET` vs `POST`) and/or SET/server log evidence (Section 7).
