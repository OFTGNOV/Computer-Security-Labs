# Lab 4 — Proxychains & Tor Execution Log & Deliverables Checklist

> **Student ID**: 2301563  
> **Module**: Computer Security — Lab 4: Using Proxychains for Anonymous Hacking  
> **Environment**: Isolated VirtualBox (`LabNet` `192.168.100.0/24` with NAT Internet Egress — Kali Linux Single-VM Setup)

---

## 1. Lab Environment & Proxychains Configuration Record

| Component | Machine / Service / File | Expected Setting / Status | Configured & Verified? |
| :--- | :--- | :--- | :---: |
| **Attacker VM** | Kali Linux (`kali-linux-2026.3-virtualbox-amd64`) | `192.168.100.3` (NAT Network `LabNet` with Internet access) | [x] |
| **Packages Installed** | `proxychains4`, `tor`, `whois`, `curl`, `dnsutils`, `firefox-esr` | Verified via `proxychains4 --help` & `tor --version` (`Tor 0.4.9.16`, `proxychains-ng 4.17`) | [x] |
| **Chain Mode** | `/etc/proxychains4.conf` | `dynamic_chain` enabled; `#strict_chain` commented out | [x] |
| **DNS Protection** | `/etc/proxychains4.conf` | `proxy_dns` enabled (`remote_dns_subnet 224`) | [x] |
| **Proxy List Entry** | `/etc/proxychains4.conf` (`[ProxyList]`) | `socks5 127.0.0.1 9050` (`#socks4 127.0.0.1 9050` disabled) | [x] |
| **Tor Daemon** | `tor.service` / `tor@default.service` | `active (exited)` master wrapper; `tor` PID `14932` listening on `127.0.0.1:9050` (`100% Bootstrapped`) | [x] |
| **Pre-Lab Snapshot** | VirtualBox Snapshot (`Pre-Lab4-Proxychains-Ready`) | Saved on `D:\VMs\VirtualBox` | [x] |

---

## 2. Phase 1 & Phase 2 Network Anonymity & Privacy Observation Log

Record your observed IP addresses, countries/ISPs, and diagnostic outputs as you execute each task:

| Task / Activity | Command / Action Executed | Observed Output (IP / Resolver / Country / Notes) |
| :--- | :--- | :--- |
| **Phase 1, Task 3** | `grep -v "^#" /etc/proxychains4.conf \| grep -v "^$"` | Confirmed `dynamic_chain`, `proxy_dns`, `remote_dns_subnet 224`, `socks5 127.0.0.1 9050` |
| **Phase 1, Task 4A** | Direct Firefox → `https://dnsleaktest.com` | Baseline Public IP: `72.252.164.182` \| Country: `Kingston, Jamaica` |
| **Phase 1, Task 4B** | `proxychains firefox https://dnsleaktest.com` | Tor Exit Node IP #1: `192.42.116.111` \| DNS: `192.42.116.138`, `.38`, `.8` (`Church of Cyberology`, `Netherlands`) |
| **Phase 1, Task 5** | `proxychains4 whois example.com` | `[proxychains] Dynamic chain ... 127.0.0.1:9050 ... whois.verisign-grs.com:43 ... OK` (Routed via Tor) |
| **Phase 2, Act 1.1** | `curl ifconfig.me ; echo` | Direct Public IP: `72.252.164.182` (matches baseline ISP IP) |
| **Phase 2, Act 1.2** | `proxychains curl ifconfig.me ; echo` | Proxied Public IP: `192.42.116.111` (Tor Exit Node IP prior to rotation) |
| **Phase 2, Act 1.3** | `nslookup google.com` | Local DNS Server over UDP port 53 direct query |
| **Phase 2, Act 1.4** | `proxychains nslookup google.com` *(vs. `-vc 1.1.1.1`)* | Default UDP leaked to `192.168.1.1#53` (`192.178.50.46`); forced TCP (`-vc`) routed via `127.0.0.1:9050 -> 1.1.1.1:53` (`142.251.39.142`) |
| **Phase 2, Act 2** | `sudo service tor restart` → `proxychains curl ifconfig.me ; echo` | Rotated Tor Exit IP #2: `80.67.167.81` (`ifconfig.me:80 ... OK` — new Tor circuit/identity) |
| **Phase 2, Act 3** | `proxychains firefox https://coveryourtracks.eff.org` | Unique fingerprint among `348,251` tested (`18.41 bits` of identifying information) |

---

## 3. Phase 2 Browser Fingerprinting Observations (`coveryourtracks.eff.org`)

| Fingerprint Attribute | Observed Value in Kali Firefox | Why It Still Leaks Identity Even Behind Tor |
| :--- | :--- | :--- |
| **Screen Size & Color Depth** | `1366x643x24` (`12.98 bits`, 1 in `8,098.86`) | VirtualBox viewport height (`643` px) creates a highly distinctive resolution bucket. |
| **System Fonts** | `Arial, Arial Narrow, Bitstream Vera Sans Mono, Bookman Old Style, Century, Century Schoolbook, Courier, Courier New, Helvetica, Palatino, Palatino Linotype, Times, Times New Roman` (`6.89 bits`, 1 in `118.45`) | Enumerated Linux/Debian font list distinguishes Kali Linux from Windows/macOS users. |
| **Browser Version (`User-Agent`)** | `Mozilla/5.0 (X11; Linux x86_64; rv:153.0) Gecko/20100101 Firefox/153.0` (`4.94 bits`, 1 in `30.74`) | Reports exact `Firefox 153.0` version and `X11; Linux x86_64` architecture headers. |
| **OS & Hardware Clues** | `Platform: Linux x86_64` (`2.38 bits`), `WebGL: Mesa--llvmpipe, or similar` (`7.74 bits`), `Hardware Concurrency: 2` (`5.78 bits`), `Time Zone: America/New_York` (`3.58 bits`, Offset `300`) | Software WebGL renderer (`llvmpipe`), 2 vCPUs, and timezone expose the virtualized Linux VM environment. |

---

## 4. Screenshots Checklist

All deliverable screenshots verified in `Labs/Lab4/Deliverables/`:

- [x] `01_task1_task2_install_verif.png` — **Phase 1 (Tasks 1 & 2)**: Kali terminal showing `tor` (`0.4.9.16-1`) installation, `tor --version`, and `proxychains4 --help`.
- [x] `02_task3_proxychains_conf.png` — **Phase 1 (Task 3)**: Output of `grep -v "^#" /etc/proxychains4.conf | grep -v "^$"` verifying `dynamic_chain`, `proxy_dns`, and `socks5 127.0.0.1 9050`.
- [x] `03_task4_tor_status_and_baseline_ip.png` — **Phase 1 (Task 4A)**: `service tor status` (`active (exited)`, 100% bootstrapped on `127.0.0.1:9050`) + direct browser visit to `https://dnsleaktest.com` showing original IP (`72.252.164.182`, Kingston, Jamaica).
- [x] `04_task4_proxied_dnsleaktest.png` — **Phase 1 (Task 4B)**: Firefox launched via `proxychains firefox https://dnsleaktest.com` showing foreign Tor Exit Node IP (`192.42.116.111`) and Netherlands DNS servers (`Church of Cyberology`).
- [x] `05_task5_proxychains_whois.png` — **Phase 1 (Task 5)**: Terminal output of `proxychains4 whois example.com` showing `Dynamic chain ... 127.0.0.1:9050 ... whois.verisign-grs.com:43 ... OK` and IANA WHOIS record.
- [x] `06_phase2_curl_and_nslookup_leak_check.png` — **Phase 2 (Activity 1)**: Terminal comparison of UDP `proxychains nslookup google.com` leaking to `192.168.1.1#53` vs. forced-TCP `proxychains nslookup -vc google.com 1.1.1.1` routed via `127.0.0.1:9050`.
- [x] `07_phase2_tor_identity_rotation.png` — **Phase 2 (Activity 2)**: Terminal output of `sudo service tor restart` followed by `proxychains curl ifconfig.me ; echo` proving the exit IP rotated to `80.67.167.81`.
- [x] `08_phase2_coveryourtracks_fingerprint.png` — **Phase 2 (Activity 3)**: Firefox via Proxychains on `https://coveryourtracks.eff.org` displaying unique fingerprint (`18.41 bits`), screen size (`1366x643x24`), fonts, browser version, and OS clues.

---

## 5. Report Link

- Google Doc / Report URL: https://docs.google.com/document/d/1D_n0qLMDgZ-qQBYu-hqxhiiVX8EnONgZ2LT-91755s0/edit?usp=drivesdk
