#!/usr/bin/env python3
"""Organizer helper (PRIVATE). Prints the clue values for the CTF.
Edit the constants, then run: python3 make_clue.py
"""
import hashlib

OWNER = "ethiopia-kazanchis88"    # EXACT GitHub account that owns both repos
DIRECTORY = "ethiopia"            # repo with GitHub Pages; its name is the hashed word (crackable with rockyou.txt)
NOTE_REPO = "ethiopia-cmc-1990"   # repo with the three notes; shown on /ethiopia/archive/ as "git-repo: ..."
FLAG = "CSEC{D4n1_1s_f0un6_in_jup1t3r_h0t31}"
SHIFT = 8                         # Caesar shift (Dani posted his message on December 8)
PHOTO = "%s_bole-sky.jpg" % OWNER  # the FILENAME is a clue: it names the GitHub account


def caesar(text, k):
    out = []
    for ch in text:
        if ch.isascii() and ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base + k) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)


h = hashlib.md5(DIRECTORY.encode()).hexdigest()
enc = caesar(FLAG, SHIFT)
assert caesar(enc, -SHIFT) == FLAG

print("Player photo : %s" % PHOTO)
print("Pages site   : https://%s.github.io/%s/" % (OWNER, DIRECTORY))
print("robots.txt   : https://%s.github.io/%s/robots.txt" % (OWNER, DIRECTORY))
print("archive      : https://%s.github.io/%s/archive/   -> git-repo: %s" % (OWNER, DIRECTORY, NOTE_REPO))
print("note repo    : https://github.com/%s/%s" % (OWNER, NOTE_REPO))
print("MD5 of dir   : %s" % h)
print("Encrypted flag (goes in note_2.txt): %s" % enc)
print()
print("# prepare the photo (run in organizer/dist, with your real JPEG saved as %s):" % PHOTO)
print("exiftool -all= -overwrite_original %s" % PHOTO)
print('exiftool -UserComment="directory=%s" -overwrite_original %s' % (h, PHOTO))
print("exiftool %s | grep -Ei 'file name|user comment'" % PHOTO)
