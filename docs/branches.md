# Branch map

| Module / area | Branch | Code paths |
|---------------|--------|------------|
| Backend API and tweaks | `feature/backend` | `backend/` |
| Frontend UI | `feature/frontend` | `frontend/src/` |
| Installer and build | `chore/packaging` | `build.bat`, `installer/` |
| Docs, CI, tooling | `chore/<short-desc>` | `docs/`, `.github/`, `CLAUDE.md` |

Conflict hotspots: `CHANGELOG.md`, `frontend/package-lock.json`, `backend/tweaks.py` (shared tweak list).
