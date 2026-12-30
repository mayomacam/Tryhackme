# welcome
# nmap
```
─[mayomacam@parrot]─[~]
└──╼ $nmap -v -A -p- -Pn 10.49.148.120
Host discovery disabled (-Pn). All addresses will be marked 'up' and scan times may be slower.
Starting Nmap 7.95 ( https://nmap.org ) at 2026-12-30 16:45 IST
NSE: Loaded 157 scripts for scanning.
NSE: Script Pre-scanning.
Initiating NSE at 16:45
Completed NSE at 16:45, 0.00s elapsed
Initiating NSE at 16:45
Completed NSE at 16:45, 0.00s elapsed
Initiating NSE at 16:45
Completed NSE at 16:45, 0.00s elapsed
Initiating Parallel DNS resolution of 1 host. at 16:45
Completed Parallel DNS resolution of 1 host. at 16:45, 2.02s elapsed
Initiating Connect Scan at 16:45
Scanning 10.49.148.120 [65535 ports]
Discovered open port 8080/tcp on 10.49.148.120
Discovered open port 22/tcp on 10.49.148.120
Connect Scan Timing: About 14.42% done; ETC: 16:48 (0:03:04 remaining)
Connect Scan Timing: About 28.91% done; ETC: 16:48 (0:02:30 remaining)
Connect Scan Timing: About 52.98% done; ETC: 16:48 (0:01:21 remaining)
Completed Connect Scan at 16:47, 135.03s elapsed (65535 total ports)
Initiating Service scan at 16:47
Scanning 2 services on 10.49.148.120
Completed Service scan at 16:47, 6.17s elapsed (2 services on 1 host)
NSE: Script scanning 10.49.148.120.
Initiating NSE at 16:47
Completed NSE at 16:47, 5.11s elapsed
Initiating NSE at 16:47
Completed NSE at 16:47, 0.18s elapsed
Initiating NSE at 16:47
Completed NSE at 16:47, 0.00s elapsed
Nmap scan report for 10.49.148.120
Host is up (0.038s latency).
Not shown: 65533 filtered tcp ports (no-response)
PORT     STATE SERVICE VERSION
22/tcp   open  ssh     OpenSSH 9.6p1 Ubuntu 3ubuntu13.5 (Ubuntu Linux; protocol 2.0)
| ssh-hostkey: 
|   256 b4:05:af:d0:27:ea:59:f6:ce:07:9c:55:8b:0a:00:5b (ECDSA)
|_  256 63:ea:6f:3b:36:b6:11:5b:74:fd:08:7f:70:b0:4f:65 (ED25519)
8080/tcp open  http    Gunicorn
|_http-server-header: gunicorn
|_http-title: The CypherCreek Cyberspace
| http-methods: 
|_  Supported Methods: HEAD GET OPTIONS
Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel

NSE: Script Post-scanning.
Initiating NSE at 16:47
Completed NSE at 16:47, 0.00s elapsed
Initiating NSE at 16:47
Completed NSE at 16:47, 0.00s elapsed
Initiating NSE at 16:47
Completed NSE at 16:47, 0.00s elapsed
Read data files from: /usr/bin/../share/nmap
Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .
Nmap done: 1 IP address (1 host up) scanned in 148.74 seconds
```


# port 8080

![4.png]()


```
 <div id="nav">
    <a href="/">&#127968; Home</a> |
    <a href="/towncryer/">Town Cryer</a> |
    <a href="/peakbook/">PeakBook</a> |
    <a href="/trekkie/">Trekkie</a> |
    <a href="/gazette">Gazette</a> |
    <a href="/weather">Weather</a> |
    <a href="/library">Library</a> |
    <a href="/handlehunter">Handle Hunter</a> |
    <a href="/guestbook">Guestbook</a>
  </div>
<li><b>Games</b><ul><li><a href="/games/ransommit-run">Ransommit Run&trade;</a></li>
<li><a href="/games/one-eyed-hacks">One Eyed Hacks</a></li></ul></li>
      &#9658; <a href="/trekkie/map">Town Activity Map</a><br>
      &#9658; <a href="/towncryer/members">Who's on the Cryer?</a><br>
```


## /towncryer

![5.png]()



