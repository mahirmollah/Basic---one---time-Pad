#!/usr/bin/env python3
\"\"\"otp.py - Basic One-Time Pad utility (educational)

Features:
- Generate a pad file using OS CSPRNG (os.urandom)
- Encrypt/decrypt files or bytes by XOR with the pad
- Checks pad length and enforces "pad at least message length"
- WARNING: Do NOT reuse a pad. Keep pad secret.
\"\"\"

import os
from pathlib import Path

def generate_pad(path: str, length: int) -> None:
    \"\"\"Create a file filled with 'length' random bytes from OS CSPRNG.\"\"\"
    with open(path, \"wb\") as f:
        f.write(os.urandom(length))
    print(f\"Pad written to {path} ({length} bytes)\")


def xor_bytes(a: bytes, b: bytes) -> bytes:
    \"\"\"XOR two byte sequences (length of a determines result).\"\"\"
    return bytes(x ^ y for x, y in zip(a, b))


def encrypt_file(plaintext_path: str, pad_path: str, output_path: str) -> None:
    ppath = Path(plaintext_path)
    pad = Path(pad_path)
    out = Path(output_path)

    mlen = ppath.stat().st_size
    plen = pad.stat().st_size
    if plen < mlen:
        raise ValueError(f\"Pad too short ({plen} < {mlen}). Generate a longer pad.\")

    with ppath.open(\"rb\") as pm, pad.open(\"rb\") as pp, out.open(\"wb\") as outp:
        msg = pm.read()
        pad_bytes = pp.read(len(msg))
        cipher = xor_bytes(msg, pad_bytes)
        outp.write(cipher)
    print(f\"Encrypted {plaintext_path} -> {output_path} (used {len(msg)} pad bytes)\")


def decrypt_file(cipher_path: str, pad_path: str, output_path: str) -> None:
    # Same operation (XOR)
    encrypt_file(cipher_path, pad_path, output_path)


def encrypt_bytes(msg: bytes, pad_bytes: bytes) -> bytes:
    if len(pad_bytes) < len(msg):
        raise ValueError(\"Pad too short\")
    return xor_bytes(msg, pad_bytes[:len(msg)])


def main():
    import argparse
    parser = argparse.ArgumentParser(description=\"Basic OTP utility\")
    sub = parser.add_subparsers(dest=\"cmd\")

    g = sub.add_parser(\"gen\", help=\"Generate pad file\")
    g.add_argument(\"padfile\")
    g.add_argument(\"length\", type=int, help=\"bytes\")

    e = sub.add_parser(\"enc\", help=\"Encrypt file with pad\")
    e.add_argument(\"plaintext\")
    e.add_argument(\"padfile\")
    e.add_argument(\"out\")

    d = sub.add_parser(\"dec\", help=\"Decrypt file with pad\")
    d.add_argument(\"ciphertext\")
    d.add_argument(\"padfile\")
    d.add_argument(\"out\")

    args = parser.parse_args()
    if args.cmd == \"gen\":
        generate_pad(args.padfile, args.length)
    elif args.cmd == \"enc\":
        encrypt_file(args.plaintext, args.padfile, args.out)
    elif args.cmd == \"dec\":
        decrypt_file(args.ciphertext, args.padfile, args.out)
    else:
        parser.print_help()


if __name__ == \"__main__\":
    main()
