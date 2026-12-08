# Lab 7 — Vulnerability Assessment Tool Comparison Execution Log & Deliverables Checklist

> **Student ID**: 2301563  
> **Institution**: University of Technology, Jamaica — School of Computing & Information Technology (SCIT)  
> **Module**: CNS4001 — Computer Security | Lab 7: Vulnerability Assessment Tool Comparison  
> **Environment**: Oracle VirtualBox (`D:\VMs\VirtualBox`) — Kali Linux VM (`kali-linux-2026.3-virtualbox-amd64`, 4 GB RAM, `192.168.100.3/24`) + Metasploitable 2 VM (`192.168.100.4`, MAC `08:00:27:72:d0:8b`) on Isolated VirtualBox NAT Network (`LabNet` `192.168.100.0/24`)

---

## 1. Lab Environment & Pre-Lab Setup Record

| Component | Expected Setting / Command | Recorded Value / Status | Verified? |
| :--- | :--- | :--- | :---: |
| **Hypervisor & VM Storage** | Oracle VirtualBox (`D:\VMs\VirtualBox`) | Oracle VirtualBox on Windows Host (`D:\VMs\VirtualBox`) | [x] |
| **Isolated Virtual Network** | VirtualBox NAT Network (`LabNet`, `192.168.100.0/24`) — *No Bridged NIC!* | `LabNet` (`192.168.100.0/24`, GW `.1`, DHCP `.2`) | [x] |
| **Kali Linux Attacker VM** | `kali-linux-2026.3-virtualbox-amd64` | IP: `192.168.100.3/24` (`eth0`) \| MAC: `08:00:27:c3:fb:76` \| RAM: `4 GB` | [x] |
| **Metasploitable 2 Target VM** | `Metasploitable.vmdk` (`metasploitable.localdomain`) | IP: `192.168.100.4` \| MAC: `08:00:27:72:d0:8b` (VirtualBox NIC) | [x] |
| **OpenVAS / GVM Stack** | `sudo apt install openvas`, `sudo gvm-setup`, `sudo gvm-start` (`:9392`) | **NVT**: `Current` (`20261207T0552`); **CERT**: succeeded (`21:22 UTC`); **SCAP/GVMD_DATA**: blocked after 3+ hrs (`configs` = `0 rows`) | [x] *(Logged)* |
| **Nessus Essentials** | Free 16-IP activation via `tenable.com/products/nessus/nessus-essentials` | Free activation license issued; deferred due to 4 GB RAM & GVM/PostgreSQL lock before deadline | [x] *(Logged)* |
| **Complementary CLI Tools** | `arp-scan`, `nikto`, `nmap`, `wapiti` verified on Kali | `arp-scan 1.10.0`, `Nikto v2.6.1`, `Nmap 7.991`, `Wapiti 3.2.10` | [x] |

---

## 2. Lab Activity 1 — Target Discovery & OpenVAS / Nessus Log

### 2.1 Target Discovery Record (Step 1)
- **Discovery Command Used**: `sudo arp-scan --interface=eth0 --localnet` (`20:18 EST`)
- **Scan Performance**: 256 hosts scanned in `2.671 seconds` (`95.84 hosts/sec`), 3 hosts responded (`192.168.100.1`, `192.168.100.2`, `192.168.100.4`).
- **Metasploitable 2 IP Discovered**: **`192.168.100.4`** (MAC `08:00:27:72:d0:8b`)
- **Connectivity Check (`ping -c 3 192.168.100.4`)**: **Pass** — `3 transmitted, 3 received, 0% packet loss`, `ttl=64`, `rtt min/avg/max = 5.798 / 65.511 / 119.894 ms`.

### 2.2 OpenVAS (`GVMD_DATA` / `SCAP`) Diagnostic Telemetry & Nessus Notes (Steps 1–3)

| Metric / Checkpoint | OpenVAS (Greenbone GVM — `https://127.0.0.1:9392`) | Nessus Essentials (`https://127.0.0.1:8834`) |
| :--- | :--- | :--- |
| **Initialization Checkpoint (16:37 EST)** | GSA authenticated (`admin`); `NVT` still starting; `SCAP` (`20261207T0219`), `CERT` (`20261207T0726`), `GVMD_DATA` (`20261207T0502`) `Update in progress...`; Kali CPU ~80–100%. | Free 16-IP Essentials activation code acquired via Tenable website. |
| **3-Hour Checkpoint (19:28 EST)** | `NVT` reached **`Current` (`20261207T0552`)**; `SCAP`, `CERT`, and `GVMD_DATA` remained `Update in progress...`. | Held off to prevent OOM crash on 4 GB Kali VM while PostgreSQL/GVM remained active. |
| **Forensic Process / DB Audit (19:31 EST)** | `gvmd: Syncing` (`PID 40629`, `406 MB` / `10.1%` RAM) + `postgres 18/main` (`PID 40632`, `27.5%` CPU, `56:02` CPU-min in `CREATE INDEX`, `297 MB` RAM). `gvmd.log` confirmed `CERT` succeeded (`21:22:30 UTC`) and `SCAP` processed **18/28** NVD CVE files (`2025`: 29 min, `2026`: 43 min, stuck inside `2024`). `SELECT name FROM configs;` returned **`0 rows`**. | Architectural & TCO comparison documented in full in Lab 7 Report (Table 2). |
| **Remediation Attempted (19:36–22:55 EST)** | Applied live PostgreSQL tuning (`synchronous_commit = off`, `maintenance_work_mem = '256MB'`, `max_wal_size = '4GB'`, `checkpoint_timeout = '30min'`, `pg_reload_conf()`) + isolated `nvdcve` archives and explicitly set `Feed Import Owner` (`78eceaec-3385-11ea-b237-28d24461215b`). `GVMD_DATA` did not populate before submission cutoff. | Deferred cleanly prior to deadline; documented in report alongside OpenVAS vs. Nessus comparison. |

---

## 3. Lab Activity 2 — Complementary Vulnerability Tools Empirical Log

### 3.1 Nikto v2.6.1 (Web Server Assessment — `192.168.100.4:80`)
- **Exact Command**: `nikto -h http://192.168.100.4 | tee ~/lab7_nikto.txt`
- **Window & Duration**: `2026-12-07 20:37:32` → `20:45:42 (GMT-5)` (**490 seconds**; **`8,205 requests`**, `0 errors`, **`31 items reported`**)
- **Detected Server Banner**: `Apache/2.2.8 (Ubuntu) DAV/2` (`[600050]` outdated vs. 2.4.68+) & `X-Powered-By: PHP/5.2.4-2ubuntu5.10` (`[600625]` outdated vs. 8.5.8+)
- **Key Findings Observed**:
  - Active `HTTP TRACE` method (`[000434]` — Cross-Site Tracing / XST) and `mod_negotiation` MultiViews (`[999965]`).
  - Missing 6 security headers (`[013587]`, `[007342]`, `[007352]`): `Content-Security-Policy`, `Referrer-Policy`, `X-Content-Type-Options`, `Permissions-Policy`, `Strict-Transport-Security`, `X-Frame-Options`.
  - Exposed paths & directory indexing: `/phpinfo.php` (`CWE-552`), `/icons/`, `/doc/` (`CVE-1999-0678`), `/test/` (`CWE-548`), `/phpMyAdmin/` (`changelog.php`, `ChangeLog`, `Documentation.html`, `README`), PHP Easter eggs (`[001384]`–`[001387]`), and `ETag` inode leak (`CVE-2003-1418`, inode `92462`).
  - False-positive indicator logged: `[999967]` *"Web Server returns a valid response with junk HTTP methods which may cause false positives"*.

### 3.2 Nmap 7.991 Vulnerability Scripts (`nmap -sV --script vuln`)
- **Exact Command**: `nmap -sV --script vuln 192.168.100.4 -oN ~/lab7_nmap_vuln.txt` (saved as `08_nmap_vuln_scripts.txt`, 1,662 lines)
- **Window & Duration**: `2026-12-07 20:49:29` → `21:01:14` (**`704.98 seconds`**, 23 open TCP ports / 977 closed)
- **Key Empirical Findings Observed**:
  - `21/tcp` (`vsftpd 2.3.4`): **`CVE-2011-2523`** (CVSS **`10.0`**, `*EXPLOIT*` links to `MSF:EXPLOIT-UNIX-FTP-VSFTPD_234_BACKDOOR` & `EDB-ID:17491`/`49757`).
  - `1524/tcp` (`bindshell`): **Metasploitable root shell** (direct unauthenticated remote root).
  - `25/tcp` (`Postfix smtpd`): Actively confirmed **`VULNERABLE`** to **SSLv3 POODLE (`CVE-2014-3566`)**, **Logjam (`CVE-2015-4000`, 512-bit DHE_EXPORT)**, **Anonymous DH MitM (`512-bit`)**, and **Weak 1024-bit DH group**.
  - `5432/tcp` (`PostgreSQL 8.3.0 - 8.3.7`): Actively confirmed **`VULNERABLE`** to **SSL/TLS CCS Injection (`CVE-2014-0224`, High)**, **POODLE (`CVE-2014-3566`)**, and **Weak 1024-bit DH** + `vulners` CVEs (`CVE-2013-1902`/`CVE-2013-1903`, CVSS `10.0`).
  - `80/tcp` (`Apache 2.2.8`) & `8180/tcp` (`Tomcat 1.1`): `http-trace: TRACE is enabled`, **9 potential CSRF forms** (`/twiki/`, `/mutillidae/`, `/jsp-examples/`), and critical Apache CVEs up to `10.0` (`CVE-2010-0425`, `CVE-2011-3192`, `CVE-2007-6750`).
  - Additional exposed services: `22/tcp` (`OpenSSH 4.7p1`), `23/tcp` (`telnetd`), `53/tcp` (`ISC BIND 9.4.2`), `111/tcp` (`rpcbind`), `139/445/tcp` (`Samba 3.X`), `512–514/tcp` (`rexecd`/`rlogin`), `1099/tcp` (`java-rmi`), `2049/tcp` (`nfs`), `2121/tcp` (`ProFTPD 1.3.1`), `3306/tcp` (`MySQL 5.0.51a`), `5900/tcp` (`VNC 3.3`), `6000/tcp` (`X11`), `6667/tcp` (`UnrealIRCd` — server closed reconnects), `8009/tcp` (`ajp13`).

### 3.3 Wapiti 3.2.10 (Web Application Scanning — `/mutillidae/`)
- **Target & Timestamp**: `http://192.168.100.4/mutillidae/` | `Tue, 08 Dec 2026 02:19:12 +0000` (`21:19:12 EST`)
- **Scope & Coverage**: `folder` scope | **`14` pages crawled**
- **Confirmed Findings (3 vulnerabilities in `/mutillidae/`)**:
  1. **Content Security Policy Configuration** (`1`): `CSP is not set for URL: http://192.168.100.4/mutillidae/`
  2. **Clickjacking Protection** (`1`): `X-Frame-Options is not set`
  3. **MIME Type Confusion** (`1`): `X-Content-Type-Options is not set`
- **Empirical False-Negative Observation**: Reported `0` findings for SQL Injection, Blind SQLi, Reflected/Stored XSS, Path Traversal, and Command Execution despite Mutillidae being purposefully vulnerable — demonstrating shallow unauthenticated crawler limitations (14 pages). *(Note: `09.1` captured the unrendered Mako template; `09.2` captured the final rendered HTML report.)*

---

## 4. Deliverables & Evidence Checklist

Verified in `Labs/lab7/Deliverables/`:

- [x] `01_lab_network_and_target_discovery.png` — Kali `eth0` (`192.168.100.3/24`), `arp-scan 1.10.0` discovering `192.168.100.4` (`08:00:27:72:d0:8b`), and `ping -c 3` verification.
- [x] `02a_openvas_feed_sync_initial_1637.jpg` — OpenVAS GSA (`:9392`) initial feed sync status at `16:37 EST`.
- [x] `02b_openvas_feed_sync_3hr_gvmd_data_blocked_1928.jpg` — OpenVAS GSA after ~3 hours (`19:28 EST`) showing `NVT Current` while `SCAP`/`CERT`/`GVMD_DATA` remained `Update in progress...`.
- [x] `07_nikto_web_assessment.png` — Nikto v2.6.1 complete web server audit (`8,205` requests, `31` items, `490` s).
- [x] `08_nmap_vuln_scripts.png` & `08_nmap_vuln_scripts.txt` — Nmap 7.991 `-sV --script vuln` terminal capture (`CVE-2011-2523` `vsftpd 2.3.4`) and complete 1,662-line scan report.
- [x] `09.1_wapiti_mutillidae_scan_and_report.png` & `09.2_wapiti_mutillidae_scan_and_report.png` — Wapiti 3.2.10 Mutillidae report captures (unrendered template & rendered HTML summary/details).
- [x] `link to lab7 doc.txt` — Saved Google Doc URL.
- [x] **Lab 7 Report (`Lab 7 Report - 2301563`)** — Created in Google Drive `Lab 7` folder with full analysis, transparent `GVMD_DATA`/Nessus logging, prioritized mitigation roadmap, and all 4 debriefing discussion answers.

---

## 5. Report Link

- Google Doc / Report URL (`Lab 7 Report - 2301563`): https://docs.google.com/document/d/1dtA5EcpiNP8bydqV7Zy-KM3OCJLnHih44LtURRlgepk/edit
