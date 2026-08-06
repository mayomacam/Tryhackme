#!/usr/bin/env python3

import requests
import time
import xml.etree.ElementTree as ET
from pprint import pprint

# ===== Configuration =====

# for vault and primary setup at start
STORAGE_ACCOUNT = "cryptocabanaf5scjagc"
BACKUPS_CONTAINER = "vault"
WEB_LINK = "blob.core.windows.net/"

#const STORAGE_ACCOUNT = "cryptocabanaf5scjagc";
#const BACKUPS_CONTAINER = "backups";
#const BACKUP_SAS = "?sv=2022-11-02&ss=b&srt=sco&sp=rl&se=2099-12-31T23:59:59Z&st=2024-01-01T00:00:00Z&spr=https&sig=ZAo05W8KXdSLM9afYCNGogNRV2N5a6aB4dQI3LXz%2Fh0%3D";

BACKUP_SAS = "sv=2022-11-02&ss=b&srt=sco&sp=rl&se=2099-12-31T23:59:59Z&st=2024-01-01T00:00:00Z&spr=https&sig=ZAo05W8KXdSLM9afYCNGogNRV2N5a6aB4dQI3LXz%2Fh0%3D"

# link : https://cryptocabanaf5scjagc.z13.web.core.windows.net/

  

# =============================================================================

session = requests.Session()


def print_request(prepared):
    print("\n" + "=" * 80)
    print("REQUEST")
    print("=" * 80)

    print(f"{prepared.method} {prepared.url}\n")

    for k, v in prepared.headers.items():
        print(f"{k}: {v}")

    print("\nBody")
    print("-" * 80)

    if prepared.body:
        if isinstance(prepared.body, bytes):
            print(prepared.body.decode(errors="replace"))
        else:
            print(prepared.body)
    else:
        print("<empty>")


def print_response(response, elapsed):
    print("\n" + "=" * 80)
    print("RESPONSE")
    print("=" * 80)

    print(f"Status : {response.status_code}")
    print(f"Reason : {response.reason}")
    print(f"Time   : {elapsed:.3f}s")

    print("\nHeaders")
    print("-" * 80)

    for k, v in response.headers.items():
        print(f"{k}: {v}")

    print("\nBody")
    print("-" * 80)

    if response.text:
        print(response.text)
    else:
        print("<empty>")


def send_request(method, url, headers=None, body=None):
    req = requests.Request(
        method=method,
        url=url,
        headers=headers,
        data=body
    )

    prepared = req.prepare()

    print_request(prepared)

    start = time.time()
    response = session.send(prepared)
    elapsed = time.time() - start

    print_response(response, elapsed)

    return response


# =============================================================================
# Upload
# =============================================================================

def upload_blob(text):
    blob_name = f"backup-{int(time.time()*1000)}.txt"

    url = (
        f"https://{STORAGE_ACCOUNT}.{WEB_LINK}"
        f"{BACKUPS_CONTAINER}/{blob_name}?{BACKUP_SAS}"
    )

    headers = {
        "x-ms-blob-type": "BlockBlob",
        "Content-Type": "text/plain",
    }

    print("\nUploading:", blob_name)

    response = send_request(
        "PUT",
        url,
        headers,
        text.encode()
    )

    return blob_name if response.ok else None


# =============================================================================
# Read
# =============================================================================

def read_blob(blob_name):
    url = (
        f"https://{STORAGE_ACCOUNT}.{WEB_LINK}"
        f"{BACKUPS_CONTAINER}/{blob_name}?{BACKUP_SAS}"
    )

    print("\nReading:", blob_name)

    response = send_request("GET", url)

    if response.ok:
        print("\nBlob Content")
        print("-" * 80)
        print(response.text)


# =============================================================================
# List
# =============================================================================

def list_blobs():
    url = (
        f"https://{STORAGE_ACCOUNT}.{WEB_LINK}"
        f"{BACKUPS_CONTAINER}"
        f"?restype=container&comp=list&{BACKUP_SAS}"
    )

    print("\nListing blobs")

    response = send_request("GET", url)

    if not response.ok:
        return

    print("\nBlob Names")
    print("-" * 80)

    root = ET.fromstring(response.text)
    ET.indent(root, space="    ")

    #for blob in root.findall(".//Blob"):
        #print(blob.findtext("Name"))
    print(
    ET.tostring(
        root,
        encoding="unicode"
    ))


# =============================================================================
# Menu
# =============================================================================

def menu():
    while True:
        print("\n")
        print("=" * 80)
        print("Azure Blob Tester")
        print("=" * 80)
        print("1. Upload blob")
        print("2. Read blob")
        print("3. List blobs")
        print("4. Exit")

        choice = input("\nChoice: ").strip()

        if choice == "1":
            text = input("\nPhrase to upload: ")
            upload_blob(text)

        elif choice == "2":
            blob = input("\nBlob name: ")
            read_blob(blob)

        elif choice == "3":
            list_blobs()

        elif choice == "4":
            break

        else:
            print("Invalid option")


if __name__ == "__main__":
    menu()
