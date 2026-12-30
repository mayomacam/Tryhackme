# welcome

after much rabbit hole and previous fidning of elf, i went back to it.
and using python extract it.
i need a script that read a mp4 and read data upto 7f454c4602010100000000000000000002003e0001000000163ed60000000000de3d960000000000000000000000000000000000400038000100000000000000

from here first cut all data following from here then convert this into proper binary data then and fix header of file and generate elf file. using python



```
A video I leave for the fools who ascend,
but films become fangs when the first bytes you bend.
Strike the head from the reel, sixty-four runes overwrite,
and the elf beneath wakes to greet you tonight.
```

this is biggest clue.

prosesss: 

Read the original MP4 as raw bytes.

Find the ASCII hexadecimal string beginning with 7f454c46.

Discard everything before that position.

Save everything from that position onward into a temporary file.

Read the temporary file.

Convert the first 128 ASCII hexadecimal characters (64 bytes) into actual binary ELF header bytes.

Append the remaining original binary data unchanged.

Save the reconstructed file as .elf.







---

## Extracting the Hidden ELF from the MP4 File

After identifying the suspicious file, I started by checking its structure using `binwalk` and `exiftool`.

```
binwalk challenge-1794812965658.mp4
```

Binwalk reported several unusual signatures, including YAFFS, JBOOT and QNX4. Although these signatures initially suggested that the video might contain embedded firmware or filesystem data, I needed to investigate further before drawing any conclusions.

Next, I checked the file's metadata:

```
exiftool challenge-1794812965658.mp4
```

The output showed that it was a 46-second MP4 video with a resolution of 1920 × 1080. Nothing immediately suspicious appeared in the metadata.

### Finding the ELF Header

Since the challenge hinted at hidden ELF data, I decided to search for the ELF magic bytes. Interestingly, instead of finding the usual binary ELF signature (`7f 45 4c 46`), I found its ASCII hexadecimal representation:

```
grep -aob '7f454c46' challenge-1794812965658.mp4
```

The result pointed to offset `9846108`.

I also checked the surrounding bytes and confirmed that the marker was followed by what appeared to be a valid ELF64 header.

```
strings -a -t x challenge-1794812965658.mp4 | grep -i '7f454c46'
```

This gave me a useful starting point for extracting the hidden executable.

### The Initial Extraction Attempt

My first approach was to write a Python script that searched for the ASCII hexadecimal ELF header, converted it into its original 64-byte binary form, and appended the remaining data.

The extraction produced a file that Linux recognized as an ELF64 executable. However, when I tried inspecting it with `readelf`, I encountered an error:

```
can't read elf program headers
Reading 56 bytes extends past end of file
```

At first, this was confusing because the ELF header itself appeared to be valid.

I then examined the ELF header more closely:

```
readelf -h recovered.elf
```

One detail immediately caught my attention:

```
Start of program headers: 9846238
Entry point address:      0xd63e16
```

The program header offset was almost at the very end of the original MP4 file, whereas my extracted ELF was only 7,209 bytes long.

That explained the problem: my extraction script had discarded the original file structure, even though the ELF header contained offsets referring to the original file layout.

### Reconstructing the ELF

Instead of extracting everything after the ELF header, I changed my approach.

I preserved the entire original MP4 file, decoded the 64-byte hexadecimal ELF header, and restored that header at the beginning of the file.

This allowed the ELF's existing offsets to remain valid.

The corrected Python script successfully reconstructed the file as:

```
reconstructed.elf
```

I then verified the result using:

```
file reconstructed.elf
readelf -h reconstructed.elf
readelf -l reconstructed.elf
```

This time, `readelf` successfully parsed the program headers and identified a valid `LOAD` segment.

### Final Result

The reconstruction produced a 9,853,382-byte ELF64 executable for the x86-64 architecture.

The important lesson from this part of the challenge was that finding a valid ELF header is only the beginning. Understanding how its offsets relate to the original container is equally important.

My initial mistake was treating the ELF as a standalone payload appended to the video. In reality, preserving the original MP4 byte layout was necessary to reconstruct the executable correctly.

With that adjustment, I was able to recover the ELF structure successfully.

Clarify the reconstruction logicExplain the offsets step by step

==================


next, puzzle solve.

I solved the puzzle and verified the **shortest route — 127 moves**.

Press `R` to reset the game, then enter these keys in order, one line at a time.

```text
wdwsaaasaawwd
wwddsddwddsds
dsaaaaaa
ddwwddaaaas
wwaassdaassddw
ddsdwdddww
aaaaaswwaassd
sdddwsaaww
ddwddd
sssaaawwaassd
sdwww
ddaassdddww
```

### Controls

| Key | Movement |
|---|---|
| W | ↑ Up |
| A | ← Left |
| S | ↓ Down |
| D | → Right |
| Z | Undo |

### Final crate positions

| Crate | Target tile |
|---|---|
| A | D |
| B | F |
| C | I |
| D | J |

**Expected flag:** `BCA BGHCD`

The solution was verified through a simulated board reconstructed from your screenshot.
