# mac-organizer

A small Python script that tidies loose files in `~/Downloads` and `~/Desktop` on macOS. PDFs, Word files, spreadsheets, screenshots, videos and archives each go to their own folder. It uses only the Python 3 that ships with macOS.

It never deletes anything. Installers (`.dmg`, `.pkg`), empty files and exact duplicates are moved to `~/Downloads/_Review-to-delete` so you can check them before you delete them yourself. Folders and anything modified in the last 10 minutes are left alone.

## Use

Look first. This only prints what would move:

```sh
python3 organize.py
```

Then do it:

```sh
python3 organize.py --apply
```

Each real run writes a CSV of every move to `~/Documents/_Organize-Log/`, so you can put things back by hand.

## Make it your own

Open `organize.py` and edit the `RULES` list near the top. Each rule is a regex on the file name and a destination folder, and the first match wins. For example, to send files starting with `CS101` to a course folder, add this above the generic rules:

```python
(r"^CS101", f"{DOCS}/School/CS101"),
```

## Run it automatically

Save this as `~/Library/LaunchAgents/com.example.organize.plist`, replacing `YOU` with your user name, then run `launchctl load ~/Library/LaunchAgents/com.example.organize.plist`. It runs every 15 minutes.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.example.organize</string>
  <key>ProgramArguments</key><array>
    <string>/usr/bin/python3</string>
    <string>/Users/YOU/mac-organizer/organize.py</string>
    <string>--apply</string>
  </array>
  <key>StartInterval</key><integer>900</integer>
</dict></plist>
```

macOS may ask you to allow access to Desktop, Documents and Downloads the first time. If it runs but moves nothing, check System Settings, Privacy & Security, Files and Folders (or Full Disk Access) for `python3`.

## License

MIT
