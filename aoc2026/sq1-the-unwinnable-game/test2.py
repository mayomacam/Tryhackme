
#!/usr/bin/env python3

import hashlib
import hmac
import base64
import socket
from pathlib import Path

SALT = "ransommit-cypher-2026"

# Reproduce keygen.py
hostname = socket.gethostname()

password = hashlib.sha256(
    (hostname + SALT).encode()
).hexdigest()[:16]

print("[+] Hostname:", hostname)
print("[+] Password:", password)

# Test deterministic HMAC derivation
messages = [
    hostname,
    SALT,
    hostname + SALT
]

for message in messages:
    result = hmac.new(
        password.encode(),
        message.encode(),
        hashlib.sha256
    ).digest()

    print(f"[+] HMAC for {message}: {result.hex()}")

# Inspect encrypted bundles
queue = Path("/opt/cypher-stream/queue")

for file in queue.glob("*.enc"):
    encoded = file.read_text().strip()
    decoded = base64.b64decode(encoded)

    print(f"\n[+] File: {file.name}")
    print("[+] Encoded size:", len(encoded))
    print("[+] Decoded size:", len(decoded))
    print("[+] First 16 bytes:", decoded[:16].hex())
