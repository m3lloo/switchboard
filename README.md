# Switchboard

A local tool for switching Windows optimizations on and off. Python Flask backend, TypeScript React frontend.

```
switchboard/
├── backend/        Flask API (app.py) and the tweak list (tweaks.py)
├── frontend/       React + TypeScript + Vite
├── installer/      Inno Setup script
└── build.bat       Builds the .exe and the installer (Windows)
```

## Develop (two terminals)

**Terminal 1: backend**
```
cd backend
pip install -r requirements.txt
python app.py --dev
```

**Terminal 2: frontend**
```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Edits to React and Python reload automatically.
On macOS or Linux the app runs in demo mode, so you can build the UI anywhere.
To test real changes on Windows, run the backend terminal as administrator.

## Run as a single app

```
cd frontend && npm install && npm run build && cd ..
python backend/app.py
```

Flask serves the built frontend on http://127.0.0.1:5000 and opens your browser.

## Package for users (Windows)

1. Install Python, Node.js and Inno Setup (make sure `iscc` is on your PATH).
2. Run `build.bat`.
3. You get `dist\Switchboard.exe` and `installer-output\Switchboard-Setup.exe`.

## Add a new tweak

Add an entry to the `TWEAKS` list in `backend/tweaks.py`. A registry setting is one `RegTweak(...)` block: where the value lives, the value when applied (`on`), and the Windows default (`off`, or `None` to delete the value). The UI picks it up automatically.

## Security notes

- The server binds to `127.0.0.1` only and rejects requests for any other host name.
- Every `/api` call needs a random token that Flask puts in the page at startup, which stops other websites from calling your server.
- The browser sends only a tweak id and true/false. It never sends commands.
- Test every tweak on a virtual machine before you ship it.
