If you mean **DirBuster for subdomain enumeration**, there’s an important distinction:

**DirBuster is mainly for directory/file enumeration**, not DNS subdomain enumeration.

### DirBuster — directories

GUI:

```bash
dirbuster
```

Target:

```text
http://10.10.10.10/
```

Wordlist example:

```text
/usr/share/wordlists/dirb/common.txt
```

Or use Gobuster for the same job:

```bash
gobuster dir -u http://10.10.10.10 -w /usr/share/wordlists/dirb/common.txt
```

With extensions:

```bash
gobuster dir -u http://10.10.10.10 \
-w /usr/share/wordlists/dirb/common.txt \
-x php,html,txt,bak
```

---

## Subdomain enumeration

Use **Gobuster DNS**:

```bash
gobuster dns -d example.com \
-w /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt
```

With IP resolution:

```bash
gobuster dns -d example.com \
-w /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt \
-i
```

Example output:

```text
Found: admin.example.com
Found: dev.example.com
Found: api.example.com
```

### ffuf

Another very useful CTF option:

```bash
ffuf -u http://FUZZ.example.com \
-w /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt \
-H "Host: FUZZ.example.com"
```

For virtual-host enumeration against a known IP:

```bash
ffuf -u http://10.10.10.10/ \
-H "Host: FUZZ.example.com" \
-w subdomains.txt
```

This distinction is important:

```text
Directory enumeration:
example.com/admin
example.com/uploads
example.com/backup

Subdomain enumeration:
admin.example.com
dev.example.com
api.example.com
```

For a typical **THM/HTB workflow**, I'd usually do:

```bash
# 1. Discover services
nmap -sC -sV -p- TARGET

# 2. If HTTP exists, directory enumeration
gobuster dir -u http://TARGET \
-w /usr/share/seclists/Discovery/Web-Content/common.txt

# 3. If you have a domain, enumerate subdomains
gobuster dns -d example.com \
-w /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt

# 4. Check discovered hosts
curl -I http://dev.example.com
```

If you're doing an **HTB/THM box where you only have an IP and no domain**, tell me what `nmap` shows and I can show you how to identify and enumerate **virtual hosts/subdomains** from it.

