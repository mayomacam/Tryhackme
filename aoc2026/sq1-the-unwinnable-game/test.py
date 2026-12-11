import hashlib
import hmac

hostname = "tryhackme-2404"
salt = "ransommit-cypher-2026"

password = hashlib.sha256(
    (hostname + salt).encode()
).hexdigest()[:16]

print("Password:", password)

for message in [hostname, salt, hostname + salt]:
    result = hmac.new(
        password.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

    print(message, result)
