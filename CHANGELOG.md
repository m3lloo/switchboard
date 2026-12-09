# Changelog

## [Unreleased]

### Fixed
- Installer's "Launch Switchboard" no longer fails with "requires elevation" (code 740); it now installs to Program Files on 64-bit Windows.

### Changed
- Switchboard now opens in its own desktop window instead of the browser, with no console window.

### Added
- Release shows the installer's SHA-256; the download page explains the SmartScreen warning.

## [0.1.0] - 2026-12-09

### Added
- Single long-lived `dev` branch with one standing PR into `main`; CI runs on `dev`.
- Switchboard: Flask backend, React + TypeScript frontend, Inno Setup installer.
- Download page (`site/`) published with GitHub Pages.
- `dev.bat` and `python backend/app.py --dev` start the API and the frontend dev server together.
- CI (tests, type check, build) and automatic GitHub release with the installer.
