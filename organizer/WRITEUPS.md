# Lost in Addis - Organizer Write-up (v5)

PRIVATE. Do not publish this file, challenge.yml, challenges.json or make_clue.py.
All people, organizations and events are fictional.

## OSINT-01: The Disappearance of Dani (Medium, 400 pts)

**Skill:** Filename and metadata, hash cracking, web directories, robots.txt, GitHub, classical cipher  |  **Estimated time:** 30-50 min  |  **Flag:** `CSEC{D4n1_1s_f0un6_in_jup1t3r_h0t31}`

**Story link:** Dani's message says "sometimes, the filename tells a bigger story". The photo is named after the GitHub account that hosts the trail, and the hash that points to the first directory is in the metadata.

**Clue chain**

photo filename (`ethiopia-kazanchis88_bole-sky.jpg` = the GitHub account) + metadata (`directory=<MD5 hash>`) -> crack hash = `ethiopia` -> `https://ethiopia-kazanchis88.github.io/ethiopia/` (directory index) -> `robots.txt` -> allowed path `/ethiopia/archive/` -> `git-repo: ethiopia-cmc-1990` -> `https://github.com/ethiopia-kazanchis88/ethiopia-cmc-1990` -> three notes, only `note_2.txt` holds the flag -> shift cipher -> flag

**Official solution**

1. Look at the attachment's filename: `ethiopia-kazanchis88_bole-sky.jpg`. The part before the underscore is a GitHub account name. Then run `exiftool` on it: `User Comment: directory=<MD5 hash>`.

2. Crack only the 32-character hash (hashid, CrackStation, or `hashcat -m 0 hash.txt /usr/share/wordlists/rockyou.txt`). Result: `ethiopia`.

3. Open `https://ethiopia-kazanchis88.github.io/ethiopia/` (the account from the filename, the directory from the cracked hash). It looks like a directory listing with `readme.txt`, `robots.txt` and `todo.txt`.

4. Open `robots.txt`. The Disallow lines (`/ethiopia/private/`, `/backup/`, `/admin/`) are decoys that return 404. The Allow line gives `/ethiopia/archive/`.

5. Open `https://ethiopia-kazanchis88.github.io/ethiopia/archive/`. It shows `git-repo: ethiopia-cmc-1990`.

6. Open `https://github.com/ethiopia-kazanchis88/ethiopia-cmc-1990` and read the three files in `note/`:
   - `note_1.txt`: a decoy journal entry ending in a Base64 string that decodes to "Nice try. This is not the flag, keep looking."
   - `note_2.txt`: the real one, containing `KAMK{L4v1_1a_n0cv6_qv_rcx1b3z_p0b31}` and the line "I moved every letter forward by the day of my last message".
   - `note_3.txt`: a plain decoy journal entry.

7. Dani posted his message on December 8, so shift back by 8: `echo 'KAMK{L4v1_1a_n0cv6_qv_rcx1b3z_p0b31}' | tr 'I-ZA-Hi-za-h' 'A-Za-z'` (or CyberChef ROT13 with amount 18, or brute-force all shifts). Digits, braces and underscores stay unchanged.

8. Submit `CSEC{D4n1_1s_f0un6_in_jup1t3r_h0t31}`.

**Hints:** 10 / 20 / 30 / 40 / 50 points (see challenge.yml).

**Expected wrong answers:** the hash, `ethiopia`, the account name, the note repo name, the still-encrypted text, the decoded decoy sentence from note_1, or the plaintext without `CSEC{}`.

**Before launch**

- Name the player photo exactly `ethiopia-kazanchis88_bole-sky.jpg` (a real JPEG, not a renamed WebP) and upload it to CTFd under that name. Delete any older `bole-sky.jpg` attachment.
- Strip the photo, then add only the hash: `python3 make_clue.py` prints the exact `exiftool` commands. The `Artist` field is no longer used, so the filename is the only source of the account name.
- Two PUBLIC repos under ethiopia-kazanchis88: `ethiopia` (GitHub Pages: Settings -> Pages -> Deploy from a branch -> main / root) and `ethiopia-cmc-1990`.
- Verify the hash is crackable: `grep -nx 'ethiopia' /usr/share/wordlists/rockyou.txt` (use `gunzip -k` on the .gz first if needed).
- GitHub Pages does not create directory listings, so `site_ethiopia/index.html` imitates one. Keep it as it is.
- Use a fictional git identity: `git config user.name "Dani"` and `git config user.email "dani@example.com"`.
- Use your own or a properly licensed photo of Bole airport.
- The flag mentions a hotel. Avoid naming a real business if you do not want the story tied to it.
- Test the whole chain in a private window, logged out of GitHub, then set the challenge to Visible.
