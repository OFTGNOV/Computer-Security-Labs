# Lab 5 — Social Engineering Simulation Execution Log & Deliverables Checklist

> **Student ID**: 2301563  
> **Module**: CNS4001 — Computer Security | Lab 5: Social Engineering Simulation and Phishing Detection  
> **Environment**: Isolated VirtualBox Network (Host-Only `192.168.56.0/24` — Kali Linux VM + Ubuntu 22.04 LTS VM)

---

## 1. Scope & Authorization Statement (Section 1 — 15%)

- **Permitted Systems**: Kali Linux VM (`kali-linux-2026.3-virtualbox-amd64`, `192.168.56.101`), Ubuntu 22.04 LTS Client & Mock Portal VM (`tamai-VirtualBox`, `192.168.56.102`), and the self-hosted fictional training portal (`http://192.168.56.102:8080/`).
- **Participants**: Authorized student (`Tamai Richards`, ID `2301563`) only; zero external recipients, zero public websites, and zero public email services used.
- **Exercise Dates & Windows**: `2026-12-03` (`15:58–16:15`) for setup/cloning and `2026-12-07` (`05:35–06:24 EST`) for form-action remediation, controlled submission, and evidence preservation.
- **Credential Policy Confirmed**: Only fictional dummy credentials (`student01@example.test` / `LabOnly-Example-482!`) entered; no real passwords used.
- **Network Isolation Confirmed**: Both VMs placed on VirtualBox Host-Only `192.168.56.0/24` with NAT/Bridged adapters disabled after verifying software; simulated page never exposed to the internet.

---

## 2. Environment Setup & Baseline Record (Section 3 — 20%)

| Field | Recorded Value | Verified? |
| :--- | :--- | :---: |
| **Kali Linux IP Address** | `192.168.56.101` | [x] |
| **Client VM OS & IP Address** | Ubuntu 22.04 LTS (`enp0s3`) — `192.168.56.102/24` (`ufw`: `inactive`) | [x] |
| **Isolated Virtual Network** | VirtualBox Host-Only Network (`192.168.56.0/24`) | [x] |
| **Extra Adapters Disabled?** | Yes — NAT/Bridged adapters disabled prior to simulation | [x] |
| **Original Training Website URL** | `http://192.168.56.102:8080/` (`Apex Training Portal` via `~/apex_portal.py`) | [x] |
| **SET (`setoolkit`) Mode** | Python Credential Harvester (`APACHE_SERVER=OFF`, port `80`) | [x] |
| **Pre-Lab VM Snapshots Taken** | `Pre-Lab5-Clean` on both Kali Linux and Ubuntu 22.04 LTS (`D:\VMs\VirtualBox`) | [x] |
| **Original Site Reachable from Client?** | Yes — Firefox 130.0 loaded `http://192.168.56.102:8080/` (`200 OK`); Kali verified via `ping` + `curl` | [x] |

---

## 3. Simulated Login Page, Troubleshooting & Phishing Message Analysis (Sections 4 & 5)

### 3.1 SET Configuration & Troubleshooting Observations (Section 4)
- **Menu Path Used**: `Social-Engineering Attacks` → `Website Attack Vectors` → `Credential Harvester Attack Method` → `Site Cloner`
- **Receiving / POST-back Address Entered**: `192.168.56.101`
- **Target URL Cloned**: `http://192.168.56.102:8080/`
- **Displayed Server Address**: `http://192.168.56.101` (Credential Harvester running on port `80`)
- **Issues & Resolution Observed**:
  1. Initial `curl -I http://192.168.56.102:8080` returned `HTTP/1.0 501 Unsupported method ('HEAD')` because `apex_portal.py` initially handled `GET`/`POST` only; verified reachability via `GET` (`curl -i`, `200 OK` at `2026-12-03 16:07:35`).
  2. In `APACHE_SERVER=ON` mode, submissions redirected silently to Ubuntu without terminal output; switched `/etc/setoolkit/set.config` to `APACHE_SERVER=OFF` and stopped `apache2`.
  3. On `2026-12-07 06:02:37` and `06:04:45`, SET logged `GET / HTTP/1.1 200` but no `POST` because `setoolkit` resolved the relative `action="/login"` against `http://192.168.56.102:8080/`. Removing `action="/login"` in `~/apex_portal.py` (`<form method="POST">`) and re-cloning/ensuring `POST` routed to `http://192.168.56.101/` resolved the issue completely.

### 3.2 Simulated Phishing Message Analysis (Section 5)
- **Delivery Method Used**: Saved locally as `~/phishing_sample.txt` (no public email used).
- **Claims of Authority / Requests for Action**: Claims `"Training Support"` authority under `"Training Portal Account Review"` and instructs `"Please review your fictional training account using the link below"`.
- **Link Destination vs. Original Training Website Comparison**:
  - Original URL: `http://192.168.56.102:8080/`
  - Simulated Link URL: `http://192.168.56.101/`
  - Difference: Points to Kali's raw IP on port `80` rather than the original portal host/port, over unencrypted HTTP (`Connection not secure`).
- **Three Recipient Checks Before Submitting Credentials**:
  1. Inspect the actual hyperlink URL, scheme (`http` vs `https`), and IP/domain before clicking.
  2. Verify sender identity (`From`, `Reply-To`, `SPF`/`DKIM`/`DMARC`) for mismatches.
  3. Navigate independently via a trusted bookmark or verify out-of-band via official support channels.

---

## 4. Controlled Submission & Evidence Log (Sections 6 & 7 — 40%)

### 4.1 Controlled Submission Observations (Section 6)
- **Disposable Credentials Submitted (Once)**: `student01@example.test` / `LabOnly-Example-482!`
- **Did the simulated page load?** Yes — `http://192.168.56.101/` loaded identically to the Apex Training Portal (`2026-12-07 06:15:40`, `GET / HTTP/1.1 200`).
- **Did the submitted dummy values appear in SET?** Yes — after fixing the form `action`, SET printed `POSSIBLE USERNAME FIELD FOUND: username=student01@example.test` and `POSSIBLE PASSWORD FIELD FOUND: password=LabOnly-Example-482!`.
- **Any browser warning observed?** Yes — Ubuntu Firefox displayed the broken-padlock icon and `"Connection not secure"` warning in the site information popup for `192.168.56.101`.
- **What happened after submission?** Firefox reloaded/redirected back to the original sign-in page on the Ubuntu IP (`http://192.168.56.102:8080/`).
- **Any errors or unexpected behavior?** Recorded the prior `501 HEAD` check, `APACHE_SERVER=ON` silent redirect, and `action="/login"` resolution issue prior to the fix.

### 4.2 Timestamps, Logs & Evidence-to-Conclusion Mapping (Section 7)

| Timestamp | Evidence Artifact / Source | What It Shows | Conclusion Supported (and Limit!) |
| :--- | :--- | :--- | :--- |
| `2026-12-03 16:07:35` & `16:11:27` | Ubuntu `apex_portal.py` stdout (`01_env_and_orginal_site.png`) | `192.168.56.101` `GET /` via `curl/8.23.0` & SET Chrome UA | Proves Kali cloned the local Ubuntu mock portal cleanly over the isolated subnet. |
| `2026-12-07 05:35` / `06:15:40` | Ubuntu Firefox + Kali SET (`03_client_simulated_page_and_url.png`, `04_kali_set_captured_dummy_creds.png`) | `192.168.56.102` `GET / HTTP/1.1 200` + `"Connection not secure"` warning | Proves **page visit only**; a `GET` request alone does **not** prove form submission. |
| `2026-12-07 06:15:40+` | Kali SET Harvester output (`04_kali_set_captured_dummy_creds.png`) | `WE GOT A HIT!` showing `student01@example.test` & `LabOnly-Example-482!` | Proves the receiving listener captured the submitted dummy values; does **not** prove access to a real account. |
| `2026-12-07 06:22:01 EST` | Kali `/root/.set/` listing (`05_timestamps_and_logs_evidence.png`) | Preserved `attack_vector`, `index.html`, `set.options`, `site.template`, `web_clone/` | Proves artifacts and timestamps were preserved before stopping SET and restoring snapshots. |

---

## 5. Cleanup & Debrief Confirmation (Section 9 — 5%)

- [x] **Stopped SET / simulated server** (`Ctrl + C` on Kali SET & Ubuntu `apex_portal.py`).
- [x] **Saved all required evidence** to `Labs/Lab5/Deliverables/` **before** reverting snapshots.
- [x] **Verified dummy-data-only**: Confirmed only `student01@example.test` and `LabOnly-Example-482!` appear in screenshots and logs.
- [x] **Closed lab browser and mail/text sessions** on Ubuntu.
- [x] **Logs preserved**: System logs and history were not deleted to conceal the exercise.
- [x] **Restored disposable VM snapshots** (`Pre-Lab5-Clean`) after saving evidence.
- [x] **Instructor debrief ready**.

---

## 6. Deliverables & Screenshots Checklist

Verified in `Labs/Lab5/Deliverables/`:

- [x] `00_lab5_network_diagram.png` — Isolated Host-Only network architecture diagram (`192.168.56.0/24`).
- [x] `01_env_and_orginal_site.png` — Ubuntu IP (`192.168.56.102/24`), `ufw inactive`, `apex_portal.py` logs, and original portal in Firefox.
- [x] `02_kali_set_listener_ready.png` — Kali `setoolkit` configured (`192.168.56.101` cloning `http://192.168.56.102:8080`, listening on port `80`).
- [x] `03_client_simulated_page_and_url.png` — Ubuntu Firefox visiting `http://192.168.56.101` showing `"Connection not secure"` warning.
- [x] `04_kali_set_captured_dummy_creds.png` — Kali SET output capturing `student01@example.test` and `LabOnly-Example-482!`.
- [x] `05_timestamps_and_logs_evidence.png` — Kali `date` (`Mon Dec 7 06:22:01 AM EST 2026`) and preserved `/root/.set/` artifacts.

---

## 7. Report Link

- Google Doc / Report URL: https://docs.google.com/document/d/1t3WKNdllElGfLOaOqF_QrXXudT60P0PgJPviUM28Fzg/edit?usp=drivesdk
