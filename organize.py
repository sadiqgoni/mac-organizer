#!/usr/bin/env python3
"""Sort loose files from Downloads and Desktop into tidy folders on macOS.

Dry run by default:   python3 organize.py
Apply:                python3 organize.py --apply

It never deletes anything. Empty files, installers and exact duplicates go to
~/Downloads/_Review-to-delete so you can look before you throw them away.
Every real run writes a CSV of what moved, so you can undo by hand.
"""
import csv, hashlib, os, re, shutil, sys, time

H = os.path.expanduser("~")
DOCS = f"{H}/Documents"
REVIEW = f"{H}/Downloads/_Review-to-delete"
LOG_DIR = f"{DOCS}/_Organize-Log"

# Folders whose loose files get sorted.
SOURCES = [f"{H}/Downloads", f"{H}/Desktop"]
# Names to leave alone (folders you manage yourself).
SKIP = {"_Review-to-delete", "Projects"}
PARTIAL = (".crdownload", ".part", ".download", ".tmp", ".partial")

# (regex on file name, destination). The first match wins, so put specific rules first.
# Add your own, for example:  (r"^CS101", f"{DOCS}/School/CS101"),
RULES = [
    (r"\.(dmg|pkg)$", REVIEW),
    (r"^Screenshot |^Screen Recording ", f"{H}/Pictures/Screenshots"),
    (r"\.(jpe?g|png|heic|gif|webp)$", f"{H}/Pictures/From Downloads"),
    (r"\.(mp4|mov|m4v|mkv)$", f"{H}/Movies/Videos"),
    (r"\.pdf$", f"{DOCS}/PDFs"),
    (r"\.(docx?|rtf|odt)$", f"{DOCS}/Word Documents"),
    (r"\.(xlsx?|csv|numbers)$", f"{DOCS}/Spreadsheets"),
    (r"\.(pptx?|key)$", f"{DOCS}/Presentations"),
    (r"\.(md|txt)$", f"{DOCS}/Notes & Text"),
    (r"\.(html?|json|js|css|sql|py)$", f"{DOCS}/Code Snippets"),
    (r"\.(zip|7z|rar|tar|gz)$", f"{DOCS}/Archives"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def dest_for(name):
    for rx, d in RULES:
        if re.search(rx, name, re.I):
            return d
    return None


def unique(path):
    if not os.path.lexists(path):
        return path
    base, ext = os.path.splitext(path)
    n = 2
    while os.path.lexists(f"{base} ({n}){ext}"):
        n += 1
    return f"{base} ({n}){ext}"


def plan():
    out, seen, now = [], {}, time.time()
    for src in SOURCES:
        if not os.path.isdir(src):
            continue
        for name in sorted(os.listdir(src)):
            p = f"{src}/{name}"
            if name.startswith(".") or name.lower().endswith(PARTIAL) or name in SKIP:
                continue
            if os.path.isdir(p):
                continue  # only loose files; folders are left alone
            st = os.lstat(p)
            if now - max(st.st_mtime, st.st_birthtime) < 600:
                continue  # may still be downloading or in use
            if st.st_size == 0:
                out.append((p, REVIEW, "empty file"))
                continue
            d = dest_for(name)
            if not d:
                continue
            if d != REVIEW:
                h = sha(p)
                if h in seen:
                    out.append((p, REVIEW, f"exact duplicate of {seen[h]}"))
                    continue
                seen[h] = p
            out.append((p, d, "rule"))
    return out


def main():
    apply = "--apply" in sys.argv
    rows = plan()
    if not rows:
        print("Nothing to organize.")
        return
    w = fh = None
    log = f"{LOG_DIR}/moves-{time.strftime('%Y%m%d-%H%M%S')}.csv"
    if apply:
        os.makedirs(LOG_DIR, exist_ok=True)
        fh = open(log, "w", newline="")
        w = csv.writer(fh)
        w.writerow(["original_path", "new_path", "reason", "status"])
    for p, d, why in rows:
        target = unique(f"{d}/{os.path.basename(p)}")
        print(f"{os.path.basename(p)[:60]:60}  ->  {d.replace(H, '~')}   [{why}]")
        if apply:
            try:
                os.makedirs(d, exist_ok=True)
                shutil.move(p, target)
                w.writerow([p, target, why, "ok"])
            except Exception as e:
                w.writerow([p, target, why, f"error: {e}"])
                print("   ERROR", e)
    if fh:
        fh.close()
    print(f"\n{len(rows)} items. " + (f"Log: {log}" if apply else "Dry run. Add --apply to move."))


if __name__ == "__main__":
    main()
