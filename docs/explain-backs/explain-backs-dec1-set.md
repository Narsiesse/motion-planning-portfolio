# Explain-Backs — Dec 1 Set

Worked through one at a time, in order. Each topic: the plain-words explainer first, then a hands-on picture, then one question, with a worked answer under each.

---

## Topic 1 — The Repo and the Two Key Halves

**The book way.** A repo (short for repository) is a folder with a memory: every version of every file is kept, so any change can be checked, compared, or undone. Yours lives on GitHub, private — only you can see it. To let Beulah put files into it without your password, GitHub uses a key pair, and a pair means two halves that fit each other. The public half is like a padlock: you hand padlocks out freely, anyone can snap one shut, and showing it to people is safe by design. The private half is the one key that opens those padlocks: it never leaves Beulah's machine and is never handed to anyone. The lock you installed is called a deploy key, named "Beulah," and it opens this one repo only — read and write, nothing else on GitHub. Your first commit (one saved, labelled batch of files) went up Dec 1: commit dc9464f, 373 files, about 13.4 MB, pushed and verified from both sides. 53 files were held out on purpose by the scrub — the check that keeps things out: FROBI codename material, the CV, and the BIB status record.

**The hands-on picture.** Think of the fuel yard. The padlock on the gate is public — anyone can see it, even photograph it, and it tells them nothing they can use. The key hangs on one hook, in one office, and it never gets lent out or copied. And that key opens the yard gate only — not the office, not the trucks. The 53 held files are the load that stays off the truck until you've checked it yourself.

### Question 1
Perplexity wanted a quick update and you asked whether you could show it the key. What is safe to show, what is never shown, and why?

**Answer:** The public half is safe to show anyone — it's the padlock, public by design, and the fingerprint on the Deploy keys page is public too. The private half is never shown to anyone: it lives only on Beulah's machine and is never handed out, not in chat, not to Perplexity. That's the whole security model — one half is meant to be seen, the other half is meant to never move.

---

## Topic 2 — Lane 1's FAIL

**The book way.** Lane 1 tried a shortcut called transfer: take a model that's already good at finding animals in camera-trap photos (MegaDetectorV6 — the teacher), let it label driving frames from the CADC winter dataset, and lift those labels onto the LiDAR points, so the LiDAR detector could learn from them. Then grade it on a frozen validation set — 14 drives, set aside in advance, never trained on. The grade: Car recall 0.0311 against a bar of 0.30 or better — MISSED, by about ten times. Pedestrian recall 0.1424 against a bar of 0.10 — HELD. Truck: 0 found out of 17,883. Mechanics verdict: FAIL. Because it failed, the frozen test set was never touched — a failed gate stops the line, it doesn't get argued with. The finding underneath the numbers: a camera-trap teacher doesn't know driving scenes — it was trained on animals standing in the woods, not cars on a snowy road. The Pedestrian channel was weak but alive. So Lane 1B was designed: the Car requirement deleted openly in the new design, with Lane 1's FAIL left standing in the record — not erased, not softened.

**The hands-on picture.** It's like hiring a man who's expert at spotting deer from a trail camera to ride shotgun and call out traffic. He'll catch the pedestrian on the shoulder sometimes — that part of his eye works. But ask him to call out cars and trucks in a snowstorm on a highway and he's lost: it's not the world he learned in. You don't fix that by grading him easier. You write down that he failed, and you change the job to the part his eye actually does.

### Question 2
Lane 1 failed. What exactly missed, what held, and why does the frozen test stay untouched?

**Answer:** Car missed badly — recall 0.0311 against a bar of 0.30, about ten times short — and Truck found nothing at all. Pedestrian held: 0.1424 against a bar of 0.10. The mechanics verdict was FAIL, and a FAIL means the frozen test is never touched: the test is the final exam, and you don't spend it on a build that already failed its practice grade. The cause wasn't the machinery — it was the teacher. A camera-trap model doesn't know driving scenes. Lane 1B keeps the part that lived, the Pedestrian channel, and deletes the Car requirement openly, with this FAIL left standing.

---

## Topic 3 — The FLIR Census

**The book way.** A census means counting what's actually in a dataset before you trust anything said about it — file by file, from the data itself. The FLIR thermal dataset census checked 46,447 files, and the archive's fingerprint (its MD5) matched, so the files were the real files. The count: 80 categories declared on the label, only 16 actually annotated. Dog: 4 in training, 0 in validation. Deer: 8 in training, 0 in validation. Meanwhile car had 144,904 training labels and person 85,485 — the road classes are deep, the animal classes are a puddle. But the first census (v1) reported dog = 0 for the wrong reason: it looked up "Dog" with a capital D while the file spells it "dog" in lowercase, and the lookup failed silently — no error, just a wrong zero. The v2 census caught it by reading every count through one case-insensitive counter, with 33 assertions checking the counting itself. The lesson: verify the instrument, not just the result — a wrong zero and a true zero look identical on the page.

**The hands-on picture.** It's a dipstick that reads empty because the markings are in the wrong units. You'd pull it out, see "empty," and start planning around an empty tank — when the tank was fine and the stick was lying. Checking the stick against a known amount is five minutes. Running a whole plan on a lying stick costs the season. The census didn't just count dogs; it proved its own counting could be trusted.

### Question 3
The first FLIR census said dog = 0. Why was that zero a lie, and what did v2 do differently?

**Answer:** The zero was a lie because the lookup was case-sensitive: v1 searched for "Dog" and the dataset spells it "dog," so every dog label was silently skipped — no error, just a wrong answer. The real count is 4 dogs in training and 0 in validation, which is still nearly nothing, but it's a measured nothing. V2 read all counts through one case-insensitive counter and added 33 assertions that test the counting itself. The lesson is verify the instrument, not just the result: before I trust a number, I check the tool that produced it against something known.

---

## Topic 4 — The Twin V2 Patch

**The book way.** The twin is the full-scale LiDAR detector build, and its first job is fetching: downloading 7,481 KITTI frames (the camera-and-LiDAR recordings it trains on) from the archive. Version 1 fetched them one at a time — ask, wait, save, ask, wait, save. At that pace the projection was 9 to 19 hours. Version 2 changed exactly one thing: 16 workers fetching in parallel, like opening 16 lanes instead of one. Everything else stayed byte-identical — same files, same checks, same pins. The desk test ran 4.1 times faster. In the field it was about 100 times faster: all 6,722 frames in roughly 5 minutes. The reason the field gain beat the desk gain: the real cost was never the download itself, it was the waiting between asks — thousands of little waits stacked in a line. And the proof nothing changed in the cargo: the fetched bytes hash to the identical SHA-256 fingerprint as before. Same load, faster road.

**The hands-on picture.** One fuel truck filling one tank at a time, driving back to the rack between every load, versus a rack with 16 hoses filling at once. The fuel is the same fuel and the tanks end up just as full — you verify that by the gauge, the same way the hash verifies the bytes. What changed was never the product. It was the lineup at the rack.

### Question 4
The v2 patch made the fetch about 100 times faster in the field. What was the one change, and how do you know the data didn't change with it?

**Answer:** The one change was parallelism: v1 fetched frames one at a time, v2 fetches with 16 workers at once. Everything else in the notebook stayed byte-identical. The desk test showed 4.1 times faster, but the field showed about 100 times — 6,722 frames in about 5 minutes — because the real cost was the serial wait between requests, not the size of the downloads. And the data is proven unchanged: the fetched bytes produce the identical SHA-256 hash as v1. Same bytes, faster fetch — the patch changed the road, not the load.

---

## Topic 5 — The Disk Hunt

**The book way.** Tonight's ROS session needs a virtual machine — a whole second computer simulated inside the Mac — and a virtual machine needs disk: the plan's floor was 64 GB free. The Mac measured 29.45 GB free. Less than half the floor: the plan, as written, did not fit. Before redesigning anything, the machine itself got measured. The hunt found six Ubuntu installer files (ISOs) sitting in Downloads since March, about 3.08 GB each: one keeper — ubuntu-24.04.4-live-server-amd64.iso, the right build for this Intel Mac — plus three duplicate downloads of that same file, plus two arm64 copies, which are built for a different kind of processor and can never run on this machine. UTM, the virtual-machine app, told the same story: its installer was downloaded March 3 but never installed. The fix was housekeeping, not redesign: delete the five spare ISOs, empty the Trash, install UTM. Result: 38.64 GB free, and a server virtual machine on a growable disk — a disk file that only takes the space it has actually written — fits inside it. The lesson: measure the actual machine before you redesign the plan. The wall was never the plan. It was five copies of the same download.

**The hands-on picture.** It's the yard again: you're told the tanker won't fit the bay, and before anyone moves a wall, you walk the bay and find five spare tires and two sets of chains for a truck you don't own stacked in it. Clear the bay, and the truck fits. The measure-first habit is the same one as the tape on the yard: the number from the actual ground beats the assumption in the plan, every time.

### Question 5
The Mac was 35 GB short of the VM floor, and an hour later the Mac route was alive with no new hardware and no downloads. What actually happened?

**Answer:** Nothing was redesigned — the machine was measured. The hunt found six Ubuntu ISOs in Downloads from March, about 3 GB each: one keeper in the right build (amd64, for this Intel Mac), three duplicates of it, and two arm64 copies that could never run here. UTM's installer had also been sitting there since March, downloaded but never installed. Deleting the five spare ISOs and emptying the Trash took free space from 29.45 GB to 38.64 GB, UTM got installed, and a server VM on a growable disk fits in that. The lesson: measure the actual machine before redesigning the plan — the shortage was clutter, not capacity.

---

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
