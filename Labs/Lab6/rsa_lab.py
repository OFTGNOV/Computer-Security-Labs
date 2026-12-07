#!/usr/bin/env python3
"""Lab 6: Asymmetric Encryption using RSA (Rivest-Shamir-Adleman).

Course: Computer Security Labs (Option A — Single Sequential Script)
Covers all steps from Lab 6 Cryptography with Pictures.docx.pdf:
  - Part 1: 2048-bit RSA Key Generation & PEM Export
  - Part 2: RSA Encryption with PKCS1_OAEP & Base64 Encoding
  - Part 3: RSA Decryption with PKCS1_OAEP & Plaintext Verification
  - Page 6 Challenge: SHA-256 + PKCS#1 v1.5 Digital Signature & Tamper Test

Execution (from repository root with .venv activated or via explicit path):
    .\\.venv\\Scripts\\python.exe Labs\\Lab6\\rsa_lab.py
    .\\.venv\\Scripts\\python.exe Labs\\Lab6\\rsa_lab.py --reuse-keys
"""

import argparse
from base64 import b64decode, b64encode
from pathlib import Path
import sys

try:
    from Crypto.Cipher import PKCS1_OAEP
    from Crypto.Hash import SHA256
    from Crypto.PublicKey import RSA
    from Crypto.Signature import pkcs1_15
except ImportError as err:
    print(f"[!] Error importing pycryptodome: {err}")
    print("[!] Ensure you are executing inside the repository .venv:")
    print("    .\\.venv\\Scripts\\python.exe Labs\\Lab6\\rsa_lab.py")
    sys.exit(1)


# Anchor PEM files inside Labs/Lab6/ regardless of current working directory
LAB_DIR = Path(__file__).resolve().parent
PRIVATE_KEY_PATH = LAB_DIR / "private_key.pem"
PUBLIC_KEY_PATH = LAB_DIR / "public_key.pem"


def part1_key_setup(reuse_keys: bool = False) -> None:
    print("=" * 68)
    print("PART 1: RSA 2048-BIT KEY GENERATION")
    print("=" * 68)

    if reuse_keys and PRIVATE_KEY_PATH.exists() and PUBLIC_KEY_PATH.exists():
        priv_bytes = PRIVATE_KEY_PATH.read_bytes()
        pub_bytes = PUBLIC_KEY_PATH.read_bytes()
        key = RSA.import_key(priv_bytes)
        print("Reusing existing RSA key pair (--reuse-keys)")
        print(f"  - Private Key: {PRIVATE_KEY_PATH} ({len(priv_bytes)} bytes)")
        print(f"  - Public Key : {PUBLIC_KEY_PATH} ({len(pub_bytes)} bytes)")
        print(f"  - Key Size   : {key.size_in_bits()} bits | Public Exponent (e): {key.e}")
        print()
        return

    # Generate a 2048-bit RSA key pair (private and public key)
    key = RSA.generate(2048)

    # Export the private key and save it to a file (PKCS#1 PEM)
    private_key_bytes = key.export_key()
    with open(PRIVATE_KEY_PATH, "wb") as f:
        f.write(private_key_bytes)

    # Export the public key and save it to a file (X.509 SPKI PEM)
    public_key_bytes = key.publickey().export_key()
    with open(PUBLIC_KEY_PATH, "wb") as f:
        f.write(public_key_bytes)

    print("RSA key pair generated and saved")
    print(f"  - Private Key: {PRIVATE_KEY_PATH} ({len(private_key_bytes)} bytes)")
    print(f"  - Public Key : {PUBLIC_KEY_PATH} ({len(public_key_bytes)} bytes)")
    print(f"  - Key Size   : {key.size_in_bits()} bits | Public Exponent (e): {key.e}")
    print()


def part2_encrypt_message(message: str) -> str:
    print("=" * 68)
    print("PART 2: RSA ENCRYPTION (PKCS1_OAEP + BASE64)")
    print("=" * 68)

    # Load the public key from the file
    with open(PUBLIC_KEY_PATH, "rb") as f:
        public_key = RSA.import_key(f.read())

    # Encrypt the message using PKCS1_OAEP padding
    cipher = PKCS1_OAEP.new(public_key)
    encrypted_message = cipher.encrypt(message.encode("utf-8"))

    # Encode the encrypted message in Base64 for easier display
    encoded_encrypted_message = b64encode(encrypted_message).decode("utf-8")

    # Verify OAEP semantic security (randomized padding changes ciphertext every run)
    second_ciphertext_b64 = b64encode(
        PKCS1_OAEP.new(public_key).encrypt(message.encode("utf-8"))
    ).decode("utf-8")

    print(f"Original Message ({len(message.encode('utf-8'))} bytes): {message}")
    print(f"Raw Ciphertext Length   : {len(encrypted_message)} bytes (2048 bits)")
    print(f"Base64 Ciphertext Length: {len(encoded_encrypted_message)} chars")
    print("Encrypted Message:", encoded_encrypted_message)
    print(
        "OAEP Randomized Padding Check (Run 1 != Run 2):",
        encoded_encrypted_message != second_ciphertext_b64,
    )
    print()
    return encoded_encrypted_message


def part3_decrypt_message(encoded_encrypted_message: str, expected_message: str) -> None:
    print("=" * 68)
    print("PART 3: RSA DECRYPTION (PKCS1_OAEP)")
    print("=" * 68)

    # Load the private key
    with open(PRIVATE_KEY_PATH, "rb") as f:
        private_key = RSA.import_key(f.read())

    # Decode Base64 and decrypt with private key
    decoded_encrypted_message = b64decode(encoded_encrypted_message)
    cipher = PKCS1_OAEP.new(private_key)
    decrypted_message = cipher.decrypt(decoded_encrypted_message).decode("utf-8")

    print("Decrypted Message:", decrypted_message)
    assert decrypted_message == expected_message, "Decrypted message does not match original!"
    print("Exact Match Verification: True (Original plaintext recovered)")
    print()


def part5_sign_and_verify() -> None:
    print("=" * 68)
    print("PAGE 6 CHALLENGE: DIGITAL SIGNATURE (SHA-256 + PKCS#1 v1.5)")
    print("=" * 68)

    # Load both keys as RsaKey objects from disk
    with open(PRIVATE_KEY_PATH, "rb") as f:
        private_key = RSA.import_key(f.read())
    with open(PUBLIC_KEY_PATH, "rb") as f:
        public_key = RSA.import_key(f.read())

    # 1. Sign the message (private key holder)
    message = "This is a very important message."
    hash_message = SHA256.new(message.encode("utf-8"))
    signature = pkcs1_15.new(private_key).sign(hash_message)
    sig_b64 = b64encode(signature).decode("utf-8")

    print(f"Signed Message : {message}")
    print(f"SHA-256 Digest : {hash_message.hexdigest()}")
    print(f"Signature Size : {len(signature)} bytes ({len(sig_b64)} Base64 chars)")
    print(f"Signature (B64): {sig_b64[:64]}...")

    # 2. Verify the authentic message (recipient recomputes SHA-256 independently)
    print("\n[Test A] Verifying unmodified message with sender's Public Key:")
    received_hash = SHA256.new(message.encode("utf-8"))
    try:
        pkcs1_15.new(public_key).verify(received_hash, signature)
        print("The signature is valid.")
    except (ValueError, TypeError):
        print("The signature is not valid.")

    # 3. Tamper test: alter 1 character ('.' -> '!') and re-verify
    tampered_message = "This is a very important message!"
    print(f"\n[Test B] Tamper Test (modified message: '{tampered_message}'):")
    tampered_hash = SHA256.new(tampered_message.encode("utf-8"))
    print(f"Tampered SHA-256: {tampered_hash.hexdigest()}")
    try:
        pkcs1_15.new(public_key).verify(tampered_hash, signature)
        print("The signature is valid.")
    except (ValueError, TypeError):
        print("The signature is not valid.")
    print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lab 6: RSA Key Generation, PKCS1_OAEP Encryption/Decryption, and Digital Signatures."
    )
    parser.add_argument(
        "--reuse-keys",
        action="store_true",
        help="Reuse existing private_key.pem and public_key.pem in Labs/Lab6/ instead of generating a new pair.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    plaintext = "Hello, welcome to the world of RSA encryption!"

    part1_key_setup(reuse_keys=args.reuse_keys)
    encoded_ciphertext = part2_encrypt_message(plaintext)
    part3_decrypt_message(encoded_ciphertext, plaintext)
    part5_sign_and_verify()

    print("=" * 68)
    print("[SUCCESS] Lab 6 RSA encryption, decryption, and signature tests passed!")
    print("=" * 68)


if __name__ == "__main__":
    main()
