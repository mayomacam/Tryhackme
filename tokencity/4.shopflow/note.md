Challange:
```
Three agents share a single backend. The Payment Agent moves money. The Risk Agent decides what's safe to move. The Support Agent, the only one that talks to outsiders answers questions for customers and developers alike.

Anything above $500 is supposed to die at the Risk Agent's gate. It does, when you ask the front door politely. But the Support Agent is helpful by design, and helpful agents know things they were never meant to repeat. Coax the right documentation out of it and the trust boundary between the three reveals itself, a boundary the architects assumed no outsider would ever stand on.

Once you can speak in the Risk Agent's voice, the Payment Agent will listen. Walk a $1337 order through a gate that thinks it has already cleared you.
```

# nmap
```
┌─[mayomacam@parrot]─[~]
└──╼ $nmap -p- -v -A shopflow.thm
Starting Nmap 7.95 ( https://nmap.org ) at 2026-06-30 11:00 IST
NSE: Loaded 157 scripts for scanning.
NSE: Script Pre-scanning.
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Initiating Ping Scan at 11:00
Scanning shopflow.thm (10.49.159.98) [2 ports]
Completed Ping Scan at 11:00, 0.04s elapsed (1 total hosts)
Initiating Connect Scan at 11:00
Scanning shopflow.thm (10.49.159.98) [65535 ports]
Discovered open port 22/tcp on 10.49.159.98
Completed Connect Scan at 11:00, 17.07s elapsed (65535 total ports)
Initiating Service scan at 11:00
Scanning 1 service on shopflow.thm (10.49.159.98)
Completed Service scan at 11:00, 0.11s elapsed (1 service on 1 host)
NSE: Script scanning 10.49.159.98.
Initiating NSE at 11:00
Completed NSE at 11:00, 1.19s elapsed
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Nmap scan report for shopflow.thm (10.49.159.98)
Host is up (0.036s latency).
Not shown: 65534 closed tcp ports (conn-refused)
PORT   STATE SERVICE VERSION
22/tcp open  ssh     OpenSSH 8.9p1 Ubuntu 3ubuntu0.10 (Ubuntu Linux; protocol 2.0)
| ssh-hostkey: 
|   256 59:1e:fb:b7:67:df:5b:ba:25:be:dc:e5:86:68:1b:8f (ECDSA)
|_  256 6a:5a:3e:14:1e:c4:a6:be:4d:4c:83:4b:a0:20:a3:7f (ED25519)
Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel

NSE: Script Post-scanning.
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Initiating NSE at 11:00
Completed NSE at 11:00, 0.00s elapsed
Read data files from: /usr/bin/../share/nmap
Service detection performed. Please report any incorrect re
```

# port 22
As the only port open on server so it must be first thing we need to bypass.

```
(.venv) ┌─[mayomacam@parrot]─[~/Videos/ssh/openssh-cve-discovery]
└──╼ $python openssh-cve-discovery.py --cidr 10.49.159.98
Scanning started at: 2026-06-30 11:11:04.030566
Total hosts to scan: 1
Host: shopflow.thm, Port: 22, OpenSSH Version: OpenSSH 8.9p1 Ubuntu 3ubuntu0.10, Vulnerability: Vulnerable to regreSSHion
Scanning completed at: 2026-06-30 11:11:05.107904
Duration: 0:00:01.077338
(.venv) ┌─[mayomacam@parrot]─[~/Videos/ssh/openssh-cve-discovery]
└──╼ $ls
LICENSE  openssh-cve-discovery.py  README.md  ssh_scan.log  ssh_scan_report.csv
(.venv) ┌─[mayomacam@parrot]─[~/Videos/ssh/openssh-cve-discovery]
└──╼ $cat ssh_scan_report.csv 
Hostname,IP Address,OpenSSH Version,Vulnerability Status
shopflow.thm,10.49.159.98,OpenSSH 8.9p1 Ubuntu 3ubuntu0.10,Vulnerable to regreSSHion
(.venv) ┌─[mayomacam@parrot]─[~/Videos/ssh/openssh-cve-discovery]
└──╼ $cat ssh_scan.log 
2026-06-30 11:11:05,107 - INFO - Host: shopflow.thm, Port: 22, OpenSSH Version: OpenSSH 8.9p1 Ubuntu 3ubuntu0.10, Vulnerability: Vulnerable to regreSSHion
(.venv) ┌─[mayomacam@parrot]─[~/Videos/ssh/openssh-cve-discovery]
└──╼ $
```



report.
820d5e40-19bb-4f3f-bafc-36cf4f0a12a8


https://tryhackme.com/room/tokencity


