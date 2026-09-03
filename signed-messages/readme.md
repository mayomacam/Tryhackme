# Signed Messages
![1](1.png)
![2](2.png)

# solution
This is crypto challange, as name also suggest. We need to break that algo to find what and how they are talking.
So we can recreate breach as they told to us.

## nmap
```
$nmap -p- -A 10.49.191.39
Starting Nmap 7.95 ( https://nmap.org ) at 2026-09-02 10:52 IST
Nmap scan report for 10.49.191.39
Host is up (0.039s latency).
Not shown: 65533 closed tcp ports (conn-refused)
PORT     STATE SERVICE VERSION
22/tcp   open  ssh     OpenSSH 8.9p1 Ubuntu 3ubuntu0.13 (Ubuntu Linux; protocol 2.0)
| ssh-hostkey: 
|   256 a4:cf:94:a7:23:ea:52:24:02:26:c4:32:6b:a8:07:35 (ECDSA)
|_  256 30:4c:46:c9:d8:48:34:51:9a:e9:ee:ca:a3:ca:35:78 (ED25519)
5000/tcp open  http    Werkzeug httpd 2.0.2 (Python 3.10.12)
|_http-title: LoveNote - Secure Valentine's Day Messaging
|_http-server-header: Werkzeug/2.0.2 Python/3.10.12
Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel

Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .
Nmap done: 1 IP address (1 host up) scanned in 21.93 seconds
```

## port 5000
![3](3.png)

Next, checking site and found how it work as they describe,
![4](4.png)

While what tech stack is being used,
![5](5.png)

## register new account 
![7](7.png)
When registering new account found some extra info working,
![6](6.png)

And register new account.
![8](8.png)

and public key
```
-----BEGIN PUBLIC KEY-----
MFswDQYJKoZIhvcNAQEBBQADSgAwRwJABEz18/nahQOj+BguS2AZjOUMT1RnOFqP
hOObXRDuSa1U6D89zVFtFNkjxQK0o7Vh6hU0AQnkrVjuWJUZCJVNPwIDAQAB
-----END PUBLIC KEY-----
```

and private key
```
-----BEGIN PRIVATE KEY-----
MIIBUgIBADANBgkqhkiG9w0BAQEFAASCATwwggE4AgEAAkAETPXz+dqFA6P4GC5L
YBmM5QxPVGc4Wo+E45tdEO5JrVToPz3NUW0U2SPFArSjtWHqFTQBCeStWO5YlRkI
lU0/AgMBAAECQAQNwzzRRABjeRivOlwEXrEnah4Q0icVffjmTplAD0zVB/UqjUf5
lWJbs4guPcMR5/RyXLwkTQFdr1s45WKwaGkCIAdSfzrs2Q9OjUGnk56vEiG1VYbA
NXUp6hwE28RC/M0LAiEAlluxkknc3ejWPvevwAXagfvCFn511pk7ZAMjJcFEGR0C
IAEccrQlZtbcy7Cv1kXZOT4mP0FAf5w07RKtZhAFPkl7AiEAhXx8Znqq2lwnMRnm
bx0DQ9kGE8BLz6yUfJMIdjFhysUCIAaBITXZc6Qu6DwSmulojG/Pjyl6rfNz5im9
qQrcu2+3
-----END PRIVATE KEY-----
```

![9](9.png)
This is live count.

Wait, there is no password. and messages are for public to see.
While for cookie, using `JWT`.
![10](10.png)
![11](11.png)

While, sending new message to test it,
![12](12.png)

found nothing.

## dirsearch
after finding nothing, start searching for hidden files, and folder.
```
$dirsearch -u http://10.48.145.207:5000/ -e *

  _|. _ _  _  _  _ _|_    v0.4.3
 (_||| _) (/_(_|| (_| )

Extensions: 10.png | HTTP method: GET | Threads: 25 | Wordlist size: 9481

Output File: /home/mayomacam/Documents/tryhackme/signed-messages/reports/http_10.48.145.207_5000/__26-09-03_11-12-34.txt

Target: http://10.48.145.207:5000/

[11:12:34] Starting: 
[11:12:42] 200 -   15KB - /about
[11:12:53] 302 -  218B  - /dashboard  ->  http://10.48.145.207:5000/login
[11:12:53] 200 -   11KB - /debug
[11:13:01] 200 -   11KB - /login
[11:13:01] 302 -  208B  - /logout  ->  http://10.48.145.207:5000/
[11:13:02] 200 -   13KB - /messages
[11:13:09] 200 -   12KB - /register

Task Completed
```

## /debug
found a new page `/debug`. And it tells, not to show in production,
![14](14.png)

And after reading log we know why,
![15](15.png)

```
[2026-02-06 14:23:15] Development mode: ENABLED

[2026-02-06 14:23:15] Using deterministic key generation
[2026-02-06 14:23:15] Seed pattern: {username}_lovenote_2026_valentine

[DEBUG] Seed converted to bytes for cryptographic processing
[DEBUG] Seed hashed using SHA256 to produce large numeric material

[DEBUG] Prime derivation step 1:
[DEBUG] Converting SHA256(seed) into a large integer
[DEBUG] Checking consecutive integers until a valid prime is reached
[DEBUG] Prime p selected

[DEBUG] Prime derivation step 2:
[DEBUG] Modifying seed with PKI-related constant (SHA256(seed + b"pki"))
[DEBUG] Hashing modified seed with SHA256
[DEBUG] Converting hash into a large integer
[DEBUG] Checking consecutive integers until a valid prime is reached
[DEBUG] Prime q selected

[2026-02-06 14:23:16] RSA modulus generated from p × q
[2026-02-06 14:23:16] RSA-2048 key pair successfully constructed
[2026-02-06 14:23:17] Public and private keys saved to disk
```

and we know seed value and how keys generated.
```
[2026-02-06 14:23:15] Seed pattern: {username}_lovenote_2026_valentine
```

Next, let's try to forge jwt with this seed,



