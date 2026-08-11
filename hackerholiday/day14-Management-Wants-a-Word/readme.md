# Management Wants a Word
![1](1.png)
![2](2.png)

## challange
![3](3.png)
![4](4.png)

IT's a forensics challange.

## tool used
1. regripper (sudo apt install regripper) => for NTUSER.DAT
2. hivexsh, hivexml, hivexget (sudo apt install libhivex-bin) => windows registry hive
3. xmllint (sudo apt install libxml2-utils) => xml pretty print
4. regripper
5. pypykatz (sudo apt install python3-pypykatz)

## Solution
First [download](https://tryhackme-vm-upload.s3.eu-west-1.amazonaws.com/management-wants-a-word-forensics-hh-day-14-1785854680266.zip?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Content-Sha256=UNSIGNED-PAYLOAD&X-Amz-Credential=AKIA2YR2KKQM72S2IX6B%2F20260810%2Feu-west-1%2Fs3%2Faws4_request&X-Amz-Date=20260810T110710Z&X-Amz-Expires=120&X-Amz-Signature=c843308e031ed17895bed34a9a70e195d5e1c00e305323258687b60e684867af&X-Amz-SignedHeaders=host&x-amz-checksum-mode=ENABLED&x-id=GetObject) challange file.

and after extraction start locating info.
### chrome version
```
126.0.6478.115
```

### site - bytelotus.thm
![5](5.png)
![6](6.png)

Got first creds.
![7](7.png)

```sh
username = VeraSecretVault
password = password
url = http://bytelotus.thm:8080/login
```

While using `hivexsh and hivexml` extract registry hive data and NTUSER data.
```sh
416K -rw-rw-r-- 1 mayomacam mayomacam 414K Aug 11 10:31 default.xml
 48K -rw-rw-r-- 1 mayomacam mayomacam  48K Aug 11 10:31 sam.xml
 40K -rw-rw-r-- 1 mayomacam mayomacam  37K Aug 11 10:30 security.xml
104M -rw-rw-r-- 1 mayomacam mayomacam 104M Aug 11 10:30 software.xml
 17M -rw-rw-r-- 1 mayomacam mayomacam  17M Aug 11 10:31 system.xml
1.4M -rw-rw-r-- 1 mayomacam mayomacam 1.4M Aug 11 10:27 vera-ntuser.xml
```

After getting one creds i search all but gain nothing.
Then again read clue,
![4](4.png)

Using regripper checking registry files,
```
regripper -r SAM -f sam -a > sam.txt
Parsed Plugins file.
Launching samparse v.20220921
samparse complete.
Launching samparse v.2022092
```
And check but got not much data.
And next, used `pypykatz`
```sh
$python -m pypykatz registry SYSTEM --sam SAM --security SECURITY --software SOFTWARE
============== SYSTEM hive secrets ==============
CurrentControlSet: ControlSet001
Boot Key: 0f6f73ce89c8cda52d06fcc5131e040f
============== SAM hive secrets ==============
HBoot Key: 40399c8e6acbef513e2dae15adfdaf0610101010101010101010101010101010
Administrator:500:aad3b435b51404eeaad3b435b51404ee:1241186a4aac4f34f4bf7ace71b396a8:::
Guest:501:aad3b435b51404eeaad3b435b51404ee:31d6cfe0d16ae931b73c59d7e0c089c0:::
DefaultAccount:503:aad3b435b51404eeaad3b435b51404ee:31d6cfe0d16ae931b73c59d7e0c089c0:::
WDAGUtilityAccount:504:aad3b435b51404eeaad3b435b51404ee:1961c38510b8e33fcdb1879616d12dfc:::
vera:1000:aad3b435b51404eeaad3b435b51404ee:1241186a4aac4f34f4bf7ace71b396a8:::
============== SECURITY hive secrets ==============
Iteration count: 10240
Secrets structure format : VISTA
LSA Key: 1d2efdbdc6aacc1c5b46973ed9cb04b6394d68af331895fdfda6274d9f28babf
NK$LM Key: 400000000000000000000000000000002f31efe46aa6555fbb049e1d72fd58420256659d8d8efd295676ce2f0e1b2962725a37bffc421fa85849ed4da78594a93e239a8b261d5faa8a09f841d76292e3eab08496efd255b1b2f5022e3aad3e38
=== LSA Default Password ===
History: False
Username: UNKNOWN
Password: minivera
=== LSA DPAPI secret ===
History: False
Machine key (hex): 875427f6426f5dc4e318d1e6cfed17291295e4f7
User key(hex): b0536fa518944b2520b5a5b9f5b513e3892224a1
=== LSA DPAPI secret ===
History: True
Machine key (hex): 740a93ceb6eaaeb78f8873e7e0cff6571782a050
User key(hex): 8f7f4cf46a136376d6d29545707002ae689b4a45
=== LSASecret NL$KM ===

History: False
Secret: 
00000000:  2f 31 ef e4 6a a6 55 5f  bb 04 9e 1d 72 fd 58 42   |/1..j.U_....r.XB|
00000010:  02 56 65 9d 8d 8e fd 29  56 76 ce 2f 0e 1b 29 62   |.Ve....)Vv./..)b|
00000020:  72 5a 37 bf fc 42 1f a8  58 49 ed 4d a7 85 94 a9   |rZ7..B..XI.M....|
00000030:  3e 23 9a 8b 26 1d 5f aa  8a 09 f8 41 d7 62 92 e3   |>#..&._....A.b..|
=== LSASecret NL$KM ===

History: True
Secret: 
00000000:  2f 31 ef e4 6a a6 55 5f  bb 04 9e 1d 72 fd 58 42   |/1..j.U_....r.XB|
00000010:  02 56 65 9d 8d 8e fd 29  56 76 ce 2f 0e 1b 29 62   |.Ve....)Vv./..)b|
00000020:  72 5a 37 bf fc 42 1f a8  58 49 ed 4d a7 85 94 a9   |rZ7..B..XI.M....|
00000030:  3e 23 9a 8b 26 1d 5f aa  8a 09 f8 41 d7 62 92 e3   |>#..&._....A.b..|
============== SOFTWARE hive secrets ==============
default_logon_user: vera
```

and got lsa default password : minivera.
The particularly interesting finding in your output is:
```
=== LSA Default Password ===
Username: UNKNOWN
Password: minivera
```
That means the machine's LSA secrets contain a configured default logon password. The SOFTWARE result:
```
default_logon_user: vera
```
also strongly suggests that vera is configured as the default logon user. Correlate these two artifacts rather than assuming they are automatically the same credential.

Next, after searching more work on 
```
├── Users\<user>\AppData\Roaming\Microsoft\Protect\
│      └── <SID>\
│           └── DPAPI master keys
```

because i have this file location in our download files, which contain a encrypted data.
![8](8.png)

The important part is that the files under `Protect\<SID>` are encrypted DPAPI masterkey files. They aren't themselves the final Chrome key.
The chain is:
```
Chrome Local State
       │
       │ DPAPI blob
       ▼
DPAPI masterkey
       │
       │ decrypted using the old user's
       │ DPAPI credential material
       ▼
Chrome state key (32 bytes)
       │
       ▼
Login Data password_value
```

And in that `Protect` folder we have one masterkey there.
```
.:
total 0
0 drwxrwxr-x 1 mayomacam mayomacam 90 Aug  4 14:19 .
0 drwxrwxr-x 1 mayomacam mayomacam 14 Aug  4 14:19 ..
0 drwxrwxr-x 1 mayomacam mayomacam 90 Aug  4 14:19 S-1-5-21-2529683458-431225740-1723070931-1000

./S-1-5-21-2529683458-431225740-1723070931-1000:
total 8
0 drwxrwxr-x 1 mayomacam mayomacam  90 Aug  4 14:19 .
0 drwxrwxr-x 1 mayomacam mayomacam  90 Aug  4 14:19 ..
4 -rw-rw-r-- 1 mayomacam mayomacam 468 Aug  4 14:19 c90719ef-5b98-474e-b934-136d606a702a
4 -rw-rw-r-- 1 mayomacam mayomacam  24 Aug  4 14:19 Preferred
```

Next, 
```
xxd Preferred

00000000: ef19 07c9 985b 4e47 b934 136d 606a 702a  .....[NG.4.m`jp*
00000010: b051 d6fe 865e dd01                      .Q...^..
┌─[mayomacam@parrot]─[day14-Management-Wants-a-Word/management-wants-a-word-forensics-hh-day-14/KAPE/C/Users/vera/AppData/Roaming/Microsoft/Protect/S-1-5-21-2529683458-431225740-1723070931-1000]
└──╼ $cat Preferred 
�ɘ[NG�4m`jp\*�Q���^�
┌─[mayomacam\@parrot]─[day14-Management-Wants-a-Word/management-wants-a-word-forensics-hh-day-14/KAPE/C/Users/vera/AppData/Roaming/Microsoft/Protect/S-1-5-21-2529683458-431225740-1723070931-1000]

└──╼ $xxd -l 64 "c90719ef-5b98-474e-b934-136d606a702a"

00000000: 0200 0000 0000 0000 0000 0000 6300 3900  ............c.9.

00000010: 3000 3700 3100 3900 6500 6600 2d00 3500  0.7.1.9.e.f.-.5.

00000020: 6200 3900 3800 2d00 3400 3700 3400 6500  b.9.8.-.4.7.4.e.

00000030: 2d00 6200 3900 3300 3400 2d00 3100 3300  -.b.9.3.4.-.1.3.


$sqlite3 "Login Data" 

'SELECT origin\_url, username\_value, length(password\_value), hex(substr(password\_value,1,5)) FROM logins;'

[http://bytelotus.thm:8080/|VeraSecretVault|56|763130C88A](http://bytelotus.thm:8080/|VeraSecretVault|56|763130C88A)
```

With ai help:
```
What your output proves

Preferred contains: ef19 07c9 985b 4e47 b934 136d 606a 702a

Interpreted as a Windows GUID, that's: c90719ef-5b98-474e-b934-136d606a702a

So Preferred points directly to your only DPAPI masterkey: c90719ef-5b98-474e-b934-136d606a702a

And your Chrome database contains:

URL:       http://bytelotus.thm:8080/
Username:  VeraSecretVault
Length:    56
Prefix:    763130

763130 is: v10

So the password is definitely stored using Chrome's v10 encrypted format.
```

Then we further checks for differnt methods choose this:

#### pypykatz dpapi
pypykatz dpapi masterkey takes:
```
DPAPI masterkey file
+
prekey(s)
```
and produces the decrypted masterkey. Its documentation explicitly describes this offline workflow.

The important discovery here is: `The thing we're missing isn't another Chrome file. It's the DPAPI prekey.`

So current situation is:
```
✓ Local State
✓ Login Data
✓ Protect\<SID>\<GUID>
? DPAPI prekey
```

And then got prekey by trying with password we got, we have nt hash too, but try with gotten password first.
```
$pypykatz dpapi prekey password \
'S-1-5-21-2529683458-431225740-1723070931-1000' \
'minivera' \
-o prekeys.txt
```

then get master key with:
```
pypykatz dpapi masterkey \
'c90719ef-5b98-474e-b934-136d606a702a' \
prekeys.txt \
-o masterkeys.txt
```
And got masterkey.

And according to this chart next is `chrome localdata` decryption
```
Vera password
      ↓
DPAPI prekey
      ↓
c90719ef-5b98-474e-b934-136d606a702a
      ↓
decrypted DPAPI masterkey
      ↓
Local State encrypted_key
      ↓
Chrome state key
      ↓
Login Data v10
      ↓
saved password
```

Next, 

```
$pypykatz dpapi chrome \
  masterkeys.txt \
  "../Local State" \
  --logindata "Login Data"
  
file: Login Data user: VeraSecretVault pass: b'Wh4t1sV3raD0inG0nTh1sH0st' url: http://bytelotus.thm:8080/login
```
And got password.

Next, again clue
![4](4.png)

It's tell me patch version `1.26.29` of what that script or tool is used for encryption, as it's also there is no need for password cracker, but a good memory.
And there is backup file in `management-wants-a-word-forensics-hh-day-14/KAPE/C/Users/vera`.
`VeraCrypt 1.26.29 is a real VeraCrypt release, released June 9, 2026.`

Then next,
```
sudo mkdir -p /mnt/veracrypt
```

And then
```
$veracrypt -t backup /mnt/veracrypt/ 
Enter password for day14-Management-Wants-a-Word/management-wants-a-word-forensics-hh-day-14/KAPE/C/Users/vera/Documents/backup: 
Enter PIM for day14-Management-Wants-a-Word/management-wants-a-word-forensics-hh-day-14/KAPE/C/Users/vera/Documents/backup: 
Enter keyfile [none]: 
Protect hidden volume (if any)? (y=Yes/n=No) [No]: n
```

and we got files.
![9](9.png)

THM(1t_w4s_V3r4_A11_AlOng?!}










hivexml LOG2 > '/home/mayomacam/Documents/tryhackme/hackerholiday/day14-Management-Wants-a-Word/appdata-ntuser2.xml'

