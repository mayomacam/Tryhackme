# Scheme Catcher
![1](1.png)
![2](2.png)

# solution
Start with nmap

## nmap
```
$nmap -p- -A -v 10.48.189.236
Starting Nmap 7.95 ( https://nmap.org ) at 2026-09-03 11:29 IST
Not shown: 65532 closed tcp ports (conn-refused)
PORT     STATE SERVICE VERSION
22/tcp   open  ssh     OpenSSH 9.6p1 Ubuntu 3ubuntu13.14 (Ubuntu Linux; protocol 2.0)
| ssh-hostkey: 
|   256 c6:8e:1e:af:0a:2b:94:7b:3d:43:3e:41:54:0f:44:46 (ECDSA)
|_  256 9a:d5:54:41:e7:ad:d4:c1:a8:25:f4:ce:f4:75:75:8d (ED25519)
80/tcp   open  http    Apache httpd 2.4.58 ((Ubuntu))
|_http-title: Under Construction
| http-methods: 
|_  Supported Methods: GET POST OPTIONS HEAD
|_http-server-header: Apache/2.4.58 (Ubuntu)
9004/tcp open  unknown
| fingerprint-strings: 
|   DNSStatusRequestTCP, DNSVersionBindReqTCP, GetRequest, HTTPOptions, Help, JavaRMI, Kerberos, RPCCheck, RTSPRequest, SSLSessionReq, TLSSessionReq, TerminalServerCookie: 
|     Payload Storage Malhare's
|     Version 4.2.0
|     >>Invalid option
|   GenericLines, NULL: 
|     Payload Storage Malhare's
|_    Version 4.2.0
Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel

Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .
Nmap done: 1 IP address (1 host up) scanned in 36.10 seconds
```

then dirsearch
## dirsearch
```
$dirsearch -u 10.48.189.236 -e *
/usr/lib/python3/dist-packages/dirsearch/dirsearch.py:23: DeprecationWarning: pkg_resources is deprecated as an API. See https://setuptools.pypa.io/en/latest/pkg_resources.html
  from pkg_resources import DistributionNotFound, VersionConflict

  _|. _ _  _  _  _ _|_    v0.4.3
 (_||| _) (/_(_|| (_| )

Extensions: 1.png | HTTP method: GET | Threads: 25 | Wordlist size: 9481

Output File: /home/mayomacam/Documents/tryhackme/scheme-catcher/reports/_10.48.189.236/_26-09-03_11-29-11.txt

Target: http://10.48.189.236/

[11:29:11] Starting: 
[11:29:13] 403 -  278B  - /.ht_wsr.txt
[11:29:13] 403 -  278B  - /.htaccess.bak1
[11:29:13] 403 -  278B  - /.htaccess.orig
[11:29:13] 403 -  278B  - /.htaccess.sample
[11:29:13] 403 -  278B  - /.htaccess.save
[11:29:13] 403 -  278B  - /.htaccess_sc
[11:29:13] 403 -  278B  - /.htaccess_extra
[11:29:13] 403 -  278B  - /.htaccessBAK
[11:29:13] 403 -  278B  - /.htaccess_orig
[11:29:13] 403 -  278B  - /.htaccessOLD2
[11:29:13] 403 -  278B  - /.htaccessOLD
[11:29:13] 403 -  278B  - /.htm
[11:29:13] 403 -  278B  - /.html
[11:29:13] 403 -  278B  - /.httr-oauth
[11:29:13] 403 -  278B  - /.htpasswd_test
[11:29:13] 403 -  278B  - /.htpasswds
[11:29:25] 301 -  312B  - /dev  ->  http://10.48.189.236/dev/
[11:29:25] 200 -  457B  - /dev/
[11:29:37] 403 -  278B  - /server-status
[11:29:37] 403 -  278B  - /server-status/

```

## port 80
![3](3.png)

then `/dev`,
![4](4.png)

### flag1
and download zip and extract it.
```
$tree 4.2.0/
4.2.0/
└── latest
    └── beacon.bin

2 directories, 1 file
```
and got flag1. in strings of .bin file.

while,
```
Command executed
/tmp/b68vC103RH
Failed to execute the command
Command exited with status: %d
Command terminated abnormally
Payload loaded
Socket creation failed
localhost
Connection failed
GET %s HTTP/1.1
Host: localhost
Connection: close
Failed to send HTTP request
Command deleted
Successfully deleted /tmp/b68vC103RH
Failed to delete /tmp/b68vC103RH
=== Menu ===
1. Execute command
2. Load payload
3. Delete command
4. Exit
Choose an option: 
Enter key: 
Hello %s!
socket failed
setsockopt
bind failed
listen
Socket server listening on port 4444...
accept
Received command: %s
Exit command received
Invalid command: %s
EastMass
Access denied.
Access granted! Starting socket server...
```

with this has a idea what's this is all about.

## port 9004
![5](5.png)

We can see that those options match with what we got from strings, 4 options.
![6](6.png)
but have no idea how it is working, so use ghidra.
not much was found.
while searching only word `EastMass` is different or can be pass like string.
so let's try running it,
![7](7.png)

but don't know what going on.
![8](8.png)

but it take input from that 4 option menu and presetup commands.
While using `strace` i was able to see what binary trying to do,
![9](9.png)

1. with first it trying to read file in `/tmp/b68vC103RH`.
2. with 2nd option it try to check something, i with strace i wann't able to get what or where it is sending request.
we need wireshark to capture network data.

## wireshark
![11](11.png)

need a server on port 80, and we get connection request in wireshark.
![10](10.png)

```
$sudo nc -nlvp 80
Listening on 0.0.0.0 80
Connection received on 127.0.0.1 39148
GET /7ln6Z1X9EF HTTP/1.1
Host: localhost
Connection: close
```

## /7ln6Z1X9EF
![12](12.png)

got flag2. And server files,


## 4.2.0-R1-1337-server - port 9004
This is a server binary with with library files.
![13](13.png)

this is port 9004 service.
and using ghidra decompile it,
```
undefined8 update(void)

{
  uint uVar1;
  uint uVar2;
  undefined8 uVar3;
  
  puts("idx:");
  uVar1 = read_opt();
  if ((uVar1 < 0xf9) && (*(long *)(chunks + (ulong)uVar1 * 8) != 0)) {
    puts("offset:");
    uVar2 = read_opt();
    if ((ulong)uVar2 < *(ulong *)(sizes + (ulong)uVar1 * 8)) {
      puts("data:");
      read(0,(void *)((ulong)uVar2 + *(long *)(chunks + (ulong)uVar1 * 8)),
           *(long *)(sizes + (ulong)uVar1 * 8) - (ulong)uVar2);
      uVar3 = 0;
    }
    else {
      puts("Offset too large!");
      uVar3 = 1;
    }
  }
  else {
    puts("Invalid idx");
    uVar3 = 0xffffffff;
  }
  return uVar3;
}
```

This update() function is a classic heap-chunk update primitive. The important part is that the program lets you choose an offset and then writes from that offset to the end of the recorded chunk size. It's more like kernal so similar buffer-overflow attack.






THM{Welcom3_to_th3_eastmass_pwnland}
THM{byp4ss_and_pack_is_pwn_you_n33d}
