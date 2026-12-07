# Lab 6 — Asymmetric Encryption Using RSA Execution Log & Deliverables Checklist

> **Student ID**: 2301563  
> **Institution**: University of Technology, Jamaica — School of Computing & Information Technology (SCIT)  
> **Module**: CNS4001 — Computer Security | Lab 6: Asymmetric Encryption using RSA (Rivest–Shamir–Adleman)  
> **Environment**: Windows Host — Repository Python Virtual Environment (`.venv`, Python 3.15.1 + `pycryptodome 4.7.0`, No VMs Required)

---

## 1. Environment & Dependency Verification Record (Pre-Requisites & Step 1b)

| Component | Expected Setting / Command | Verified Output / Status | Verified? |
| :--- | :--- | :--- | :---: |
| **Execution Host** | Windows 10/11 Host *(No VirtualBox VMs needed)* | Windows Host (`D:\Dev\Projects\Computer-Security-Labs`) | [x] |
| **Python Interpreter** | `.\.venv\Scripts\python.exe --version` | `Python 3.15.1` *(inside `.venv`)* | [x] |
| **PyCryptodome Library** | `pip show pycryptodome` *(in `.venv`)* | `pycryptodome 4.7.0` (`Location: .venv\Lib\site-packages`) | [x] |
| **Step 1b Import Test** | `python -c "from Crypto.PublicKey import RSA; print ('PyCryptodome loaded successfully!')"` | `PyCryptodome loaded successfully!` (`7/12/2026 1:16:05 pm`) | [x] |
| **Script Location (Option A)** | `Labs/Lab6/rsa_lab.py` | Executed cleanly with both `--reuse-keys` (Run 1) & live keygen (Run 2) | [x] |

---

## 2. Step-by-Step RSA Execution & Observation Log (Parts 1–3 & Sign a Message)

| Lab Part | Action / Operation | Expected Result | Observed Output / Notes |
| :---: | :--- | :--- | :--- |
| **Part 1 (Run 1)** | Inspect pre-generated 2048-bit RSA key pair (`--reuse-keys`) | Valid PKCS#1 private & X.509 public PEM files | `private_key.pem`: `1,704 B` \| `public_key.pem`: `458 B` (`12:54:45 pm`, `2048 bits`, `e = 65537`) |
| **Part 1 (Run 2)** | Generate fresh 2048-bit RSA key pair (`python Labs\Lab6\rsa_lab.py`) | `RSA key pair generated and saved` | `private_key.pem`: `1,674 B` \| `public_key.pem`: `450 B` (`1:44:28 pm`, `2048 bits`, `e = 65537`) |
| **Part 1 (Inspect)** | Verify PEM headers (`Get-Content ... -Head 3 / -Head 2`) | `-----BEGIN PUBLIC KEY-----` & `-----BEGIN RSA PRIVATE KEY-----` | Verified: `Yes` (Figure 2 & Figure 5) |
| **Part 2** | Encrypt `"Hello, welcome to the world of RSA encryption!"` (`46 B`) via `PKCS1_OAEP` + Base64 | `256 B` raw ciphertext → `344`-char Base64; randomized padding (`Run 1 != Run 2`) | Run 1: `m+ecm0esfJhmyQ0BcHzdmg...OpQqQ==` (`344` chars) \| Run 2: `a3abHZxNi4W+W8c1UcfgjI...LyVlA==` (`344` chars) \| `OAEP Check: True` |
| **Part 3** | Base64 decode & decrypt ciphertext with `private_key.pem` (`PKCS1_OAEP`) | Exact recovery of `"Hello, welcome to the world of RSA encryption!"` | `Exact Match Verification: True (Original plaintext recovered)` on both runs |
| **Page 6 (Valid)** | Sign `"This is a very important message."` (`SHA256` + `pkcs1_15`) & verify with `public_key` | `The signature is valid.` (`256 B` / `344` Base64 chars) | Digest: `a5421c385df45ae04689738f7bec1c99685d35b42aebb574faaf0e0afc72a52f` \| Run 1 Sig: `jH9zfWIj...` \| Run 2 Sig: `Rk/jGwTA...` \| Both: `The signature is valid.` |
| **Page 6 (Tamper)** | Alter 1 char (`"."` → `"!"`), recompute `SHA256`, verify original signature | Raises `ValueError` → `The signature is not valid.` | Tampered SHA-256: `91f8c2157171add28ad1f2cfe41ef0dce3658662d74b01272a0dbb2f2b6af554` \| Both runs: `The signature is not valid.` |

---

## 3. Generated Cryptographic Artifacts Record

- **Script Path**: `Labs/Lab6/rsa_lab.py` *(Option A — Single Sequential Script)*
- **Private Key File**: `Labs/Lab6/private_key.pem`
  - Header: `-----BEGIN RSA PRIVATE KEY-----` *(PKCS#1 PEM)*
  - File Size: `1,704 bytes` (Run 1, CRLF) / `1,674 bytes` (Run 2 fresh generation, LF)
- **Public Key File**: `Labs/Lab6/public_key.pem`
  - Header: `-----BEGIN PUBLIC KEY-----` *(X.509 SubjectPublicKeyInfo PEM)*
  - File Size: `458 bytes` (Run 1, CRLF) / `450 bytes` (Run 2 fresh generation, LF)
- **Sample Plaintext Encrypted (Part 2)**: `"Hello, welcome to the world of RSA encryption!"` (`46` bytes)
- **Sample Base64 Ciphertext (Run 1 — Key Pair 1)**:
  ```text
  m+ecm0esfJhmyQ0BcHzdmgIM20hNpSOcUVTuKbYCWXbWHIJXrqmhC+KGU6i/Bnv8F9rWU0/8mk/hgI+Eu9Wij0F8gk2T8nucSoQby6SPoGBXq5GW7rU3D1UErpXxGqI8a+gtmfnu1Eo0koVa3163UWPAHJ9rlbXkKaaOR3ZHTuxEkx690pilSbjTK2WtOnHDfBmFqF9PCVZUB3qkqW/tMPabIgfVDGwSkkMtP9jTQ0qbD3x8B+rSmnfJYbFiv5rkq4g7+xWpn+PRwqT5d2a9tfrKnSwR9Px19DjJxxdFgklEhPre1Edt/x3XnKBdlUuDopirk48QdjYtAklftOpQqQ==
  ```
- **Sample Signed Message (Page 6)**: `"This is a very important message."`
- **SHA-256 Digest (Authentic)**: `a5421c385df45ae04689738f7bec1c99685d35b42aebb574faaf0e0afc72a52f`
- **SHA-256 Digest (Tampered `'!'`)**: `91f8c2157171add28ad1f2cfe41ef0dce3658662d74b01272a0dbb2f2b6af554`
- **Digital Signature (Base64 Prefix)**:
  - Run 1 (Key Pair 1): `jH9zfWIjJep9CfVcxL/Mgpu+3Ag8S3muecEBy3ByPIKO+k4At5dYi1hJ4O+zkCny...`
  - Run 2 (Key Pair 2): `Rk/jGwTAK1XIesCZ3oFk85oa2Ps8nGaAAWNppK3mY2zsJ6ZdgWvC0bCNV+ZQOJS1...`

---

## 4. Deliverables & Screenshots Checklist

All deliverable screenshots verified in `Labs/Lab6/Deliverables/`:

- [x] `01__pycryptodome_loaded_successfully.png` — **Pre-Requisites & Step 1b**: PowerShell terminal inside `(.venv)` showing `pip show pycryptodome` (`4.7.0`) and `PyCryptodome loaded successfully!`.
- [x] `02_rsa_key_pair_generated_and_saved.png` — **Part 1 (Key Generation)**: Directory listing (`private_key.pem` 1,704 B, `public_key.pem` 458 B) and PEM headers (`BEGIN PUBLIC KEY` / `BEGIN RSA PRIVATE KEY`).
- [x] `03_part2_part3_encrypt_dercrypt_output.png` — **Parts 2 & 3 (Encryption & Decryption)**: Plaintext, 344-char Base64 `PKCS1_OAEP` ciphertext, `OAEP Randomized Padding Check: True`, and exact plaintext recovery.
- [x] `04_part5_digital_signature_valid_tampered.png` — **Page 6 Challenge (Sign a Message)**: SHA-256 digest (`a5421c38...`), `[Test A]` valid signature, and `[Test B]` 1-char tamper rejection (`91f8c215...`).
- [x] `05_run_through_full_lab_with_different_keys.png` — **Consolidated End-to-End Run**: Complete `python Labs\Lab6\rsa_lab.py` execution generating fresh keys (`1,674 B` / `450 B`) with all tests passing cleanly.
- [x] **Executable Script**: `Labs/Lab6/rsa_lab.py` saved and verified (Option A).
- [x] **Generated Key Pair**: `Labs/Lab6/private_key.pem` and `Labs/Lab6/public_key.pem` verified in `Labs/Lab6/`.
- [x] **Part 4 Discussion Answers**: Written answers to all 3 discussion questions included in the Lab 6 Google Doc report.

---

## 5. Report Link

- Google Doc / Report URL (`Lab 6 Report - 2301563`): https://docs.google.com/document/d/1xKG53TwSXlzzEHqMTbVPEI_YZcf7-RfOwjLB8PsruQs/edit
