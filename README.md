# Switchboard

A Windows desktop app for switching optimizations on and off. Python Flask backend, TypeScript React frontend.

```
switchboard/
├── backend/        Flask API (app.py) and the tweak list (tweaks.py)
├── frontend/       React + TypeScript + Vite
├── site/           Download page (GitHub Pages)
├── installer/      Inno Setup script
└── build.bat       Builds the .exe and the installer (Windows)
```

## Develop (one command)

Double-click `dev.bat` (or run `python backend/app.py --dev`). It starts the Flask API and the Vite frontend together
and opens http://localhost:5173. Edits to React and Python reload automatically. Close the window to stop both.
Needs Python and Node.js installed. The first run installs the dependencies.
On macOS or Linux the app runs in demo mode, so you can build the UI anywhere.
To test real changes on Windows, run it as administrator.

## Run as a desktop app

```
cd frontend && npm install && npm run build && cd ..
python backend/app.py
```

Opens Switchboard in its own native window (Edge WebView2, already part of Windows 10/11). Closing the window quits the app.
The server inside only listens on a free port on 127.0.0.1.

## Package for users (Windows)

1. Install Python, Node.js and Inno Setup (make sure `iscc` is on your PATH).
2. Run `build.bat`.
3. You get `dist\Switchboard.exe` and `installer-output\Switchboard-Setup.exe`.

## Download page (GitHub Pages)

`site/index.html` is a single page with one download button, published to GitHub Pages by `.github/workflows/pages.yml`.
The button links to the latest release, so it needs no edits per version. One-time setup: repo Settings -> Pages -> Source: GitHub Actions.

## Add a new tweak

Add an entry to the `TWEAKS` list in `backend/tweaks.py`. A registry setting is one `RegTweak(...)` block: where the value lives, the value when applied (`on`), and the Windows default (`off`, or `None` to delete the value). The UI picks it up automatically.

## Security notes

- The server binds to `127.0.0.1` only and rejects requests for any other host name.
- Every `/api` call needs a random token that Flask puts in the page at startup, which stops other websites from calling your server.
- The browser sends only a tweak id and true/false. It never sends commands.
- Test every tweak on a virtual machine before you ship it.
