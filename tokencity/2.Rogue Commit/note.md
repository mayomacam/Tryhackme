![challange](1.png)

so start with downloading file for challange.
and find it is doing encryption on files using dns txt record which is key.

```
udp.stream eq 224


5f4514434fc47f1f661d8a73806fd436
```

![2](2.png)

then wrote  a decryption program :
```sh
#!/usr/bin/env python3

import argparse
import pathlib
import sys
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# IV recovered from the malware
IV = bytes.fromhex("4b7a9c2e1f8d3a6b4b7a9c2e1f8d3a6b")


def parse_key(key_str):
    """
    Accepts either:
        - 64 hex characters
        - 32-character ASCII key
    """

    key_str = key_str.strip()

    # Hex key
    if len(key_str) == 64:
        try:
            return bytes.fromhex(key_str)
        except ValueError:
            pass

    # Raw ASCII key
    key = key_str.encode()

    if len(key) != 32:
        raise ValueError(
            "AES-256 requires a 32-byte key "
            "(or 64 hex characters)."
        )

    return key


def decrypt_file(path, key, keep=False):

    data = pathlib.Path(path).read_bytes()

    cipher = AES.new(key, AES.MODE_CBC, IV)

    plaintext = unpad(cipher.decrypt(data), AES.block_size)

    outfile = pathlib.Path(path)

    if outfile.suffix == ".bin":
        outfile = outfile.with_suffix("")
    else:
        outfile = outfile.with_suffix(".dec")

    outfile.write_bytes(plaintext)

    if not keep:
        pathlib.Path(path).unlink()

    print(f"[+] {path} -> {outfile}")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "target",
        help="Encrypted file or directory"
    )

    parser.add_argument(
        "-k",
        "--key",
        required=True,
        help="AES key (32 ASCII chars or 64 hex chars)"
    )

    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep encrypted files"
    )

    args = parser.parse_args()

    key = parse_key(args.key)

    target = pathlib.Path(args.target)

    if target.is_file():
        decrypt_file(target, key, args.keep)

    elif target.is_dir():

        for f in target.rglob("*.bin"):
            try:
                decrypt_file(f, key, args.keep)
            except Exception as e:
                print(f"[-] {f}: {e}")

    else:
        print("Target not found.")
        sys.exit(1)


if __name__ == "__main__":
    main()
````

let's do final decryption.
But didnt work and i was in rabbit hole.
So i focus on extracting asar file.

```
npx asar list "Users\developer\Downloads\app.asar"
```
┌─[mayomacam@parrot]─[~/Documents/tokencity/2.Rogue Commit/users_artifacts]
└──╼ $npx asar list "Users\developer\Downloads\app.asar"
Need to install the following packages:
  asar@3.2.0
Ok to proceed? (y) y
npm WARN deprecated asar@3.2.0: Please use @electron/asar moving forward.  There is no API change, just a package name change
npm WARN deprecated inflight@1.0.6: This module is not supported, and leaks memory. Do not use it. Check out lru-cache if you want a good and tested way to coalesce async requests by a key value, which is much more comprehensive and powerful.
npm WARN deprecated @types/minimatch@6.0.0: This is a stub types definition. minimatch provides its own type definitions, so you do not need this installed.
npm WARN deprecated glob@7.2.3: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me
/index.html
/main.js
/package.json
/renderer.js
/styles.css
┌─[mayomacam@parrot]─[~/Documents/tokencity/2.Rogue Commit/users_artifacts]
└──╼ $mkdir extracted
┌─[mayomacam@parrot]─[~/Documents/tokencity/2.Rogue Commit/users_artifacts]
└──╼ $npx asar extract "Users\developer\Downloads\app.asar" extracted
┌─[mayomacam@parrot]─[~/Documents/tokencity/2.Rogue Commit/users_artifacts]
└──╼ $ls -asl extracted/
total 24
0 drwxrwxr-x 1 mayomacam mayomacam  100 Jun 26 15:43 .
0 drwxrwxr-x 1 mayomacam mayomacam  922 Jun 26 15:43 ..
4 -rw-rw-r-- 1 mayomacam mayomacam  647 Jun 26 15:43 index.html
4 -rw-rw-r-- 1 mayomacam mayomacam 1763 Jun 26 15:43 main.js
4 -rw-rw-r-- 1 mayomacam mayomacam   66 Jun 26 15:43 package.json
4 -rw-rw-r-- 1 mayomacam mayomacam 1509 Jun 26 15:43 renderer.js
8 -rw-rw-r-- 1 mayomacam mayomacam 5873 Jun 26 15:43 styles.css
┌─[mayomacam@parrot]─[~/Documents/tokencity/2.Rogue Commit/users_artifacts]
└──╼ $
```

Now let's check these files too. And got logic to work on decryptor.
```
#!/usr/bin/env python3

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import os

KEY = bytes.fromhex("5f4514434fc47f1f661d8a73806fd436")
IV = bytes.fromhex("4b7a9c2e1f8d3a6b4b7a9c2e1f8d3a6b")

FILES = [
    "ai.bin",
    "dataset.bin",
    "vpn.bin",
    "notes.bin",
]


def guess_extension(data):
    if data.startswith(b"%PDF"):
        return ".pdf"

    if data.startswith(b"PK\x03\x04"):
        return ".zip"

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"

    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"

    if data.startswith(b"source_id,"):
        return ".csv"

    return ".txt"


for filename in FILES:

    print(f"[+] Decrypting {filename}")

    with open(filename, "rb") as f:
        ciphertext = f.read()

    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    plaintext = cipher.decrypt(ciphertext)

    try:
        plaintext = unpad(plaintext, AES.block_size)
        print("    [+] PKCS#7 padding removed")
    except ValueError:
        print("    [!] Invalid padding, writing raw plaintext")

    print(f"    Header: {repr(plaintext[:32])}")

    ext = guess_extension(plaintext)

    outfile = os.path.splitext(filename)[0] + ext

    with open(outfile, "wb") as f:
        f.write(plaintext)

    print(f"    [+] Saved as {outfile}\n")

print("[+] Finished.")
```

and we recovered our files.


And in pdf file, got flag:
```
THM{Wh0_Kn3w_AI_Apps_C4n_B3_m4lic10us}
```


