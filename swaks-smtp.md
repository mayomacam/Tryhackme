On Kali/Debian/Ubuntu:
```
sudo apt update
sudo apt install swaks
```
Basic SMTP probe:
```
swaks --server 10.10.10.20
```
Specify recipient:
```
swaks \
  --server 10.10.10.20 \
  --from test@example.com \
  --to admin@example.com
```
Test port 587 + STARTTLS:
```
swaks \
  --server mail.example.com \
  --port 587 \
  --tls \
  --from test@example.com \
  --to test@example.com
```
Test SMTP authentication:
```
swaks \
  --server mail.example.com \
  --port 587 \
  --tls \
  --auth \
  --auth-user test@example.com \
  --auth-password 'PASSWORD' \
  --to test@example.com
```









=============
```
sudo apt install smtp-user-enum
```
Then, against a CTF/lab system you’re authorized to test:
```
smtp-user-enum -M VRFY -U users.txt -t 10.10.10.20
```
Try RCPT instead:
```
smtp-user-enum -M RCPT -U users.txt -t 10.10.10.20
```



====

# fake smtp servers
Yes. For a **CTF/THM-style lab**, you can run a temporary fake SMTP server locally. You have a few good options.

### 1. `smtp4dev` — easiest full fake SMTP server

It gives you an SMTP listener plus a web UI where you can see captured emails.

```bash
docker run --rm -it \
  -p 2525:25 \
  -p 5000:80 \
  rnwood/smtp4dev
```

Then configure your CTF application to send mail to:

```text
SMTP host: 127.0.0.1
SMTP port: 2525
Username: none
Password: none
TLS: disabled
```

Open:

```text
http://127.0.0.1:5000
```

You'll see the emails received by the fake server.

---

### 2. Python — zero-install temporary SMTP sink

If you just want to **receive and print emails**:

```bash
python3 -m aiosmtpd -n -l 127.0.0.1:2525
```

If `aiosmtpd` isn't installed:

```bash
pip install aiosmtpd
```

Then:

```text
SMTP_HOST = 127.0.0.1
SMTP_PORT = 2525
```

This is particularly convenient for a small CTF script.

---

### 3. MailHog — excellent for web-app CTFs

MailHog is designed specifically for catching development emails.

```bash
docker run --rm -p 1025:1025 -p 8025:8025 mailhog/mailhog
```

Configure the application:

```text
SMTP server: 127.0.0.1
SMTP port: 1025
```

Then visit:

```text
http://127.0.0.1:8025
```

You can see the captured emails in the browser.

---

### 4. If the CTF target is a remote machine

This is the important part.

If your vulnerable application is running on:

```text
10.10.10.20
```

and your fake SMTP server is running on your Kali/Parrot machine:

```text
10.10.10.5
```

you **cannot use `127.0.0.1`** from the target. `127.0.0.1` means *the target itself*.

Instead configure:

```text
SMTP_HOST=10.10.10.5
SMTP_PORT=2525
```

And make sure your listener accepts connections from the VPN/interface:

```bash
ss -lntp | grep 2525
```

For a lab, you could run:

```bash
docker run --rm \
  -p 10.10.10.5:2525:25 \
  -p 10.10.10.5:5000:80 \
  rnwood/smtp4dev
```

Then the target can send mail to your machine and you can inspect the messages.

### My recommendation for THM/HTB

I'd use **MailHog** if the goal is:

```text
Web app
   |
   | SMTP
   v
MailHog
   |
   v
Browser UI
```

It's very convenient when a CTF asks you to trigger **password-reset emails, verification emails, registration links, magic links, etc.**

