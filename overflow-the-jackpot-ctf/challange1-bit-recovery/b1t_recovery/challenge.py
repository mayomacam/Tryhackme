import os
from pwn import *

key = os.urandom(4)
flag = b"THM{FAKE_FLAG_FOR_TESTING}" # fake flag, look at encrypted.bin and figure out the vulnerability in this encryption method.

encrypted = xor(flag, key)
print("Key:", key.hex())
print("Encrypted:", encrypted.hex())
print("Length:", len(encrypted))

with open("encrypted1.bin", "wb") as f:
	f.write(encrypted)

### solution
key1 = bytes.fromhex("cbcece43")

with open("encrypted.bin", "rb") as f:
    encrypted1 = f.read()

decrypted = xor(encrypted1, key1)

print(decrypted.decode(errors="replace"))
