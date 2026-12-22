# 3D Model Viewer

## Development

Run `npm install` once in this directory, then run `npm run dev`. This starts
the Flask backend on port 5000 before starting Vite. The backend uses
`backend/venv` when available; set the `PYTHON` environment variable to use a
different Python executable. The backend interpreter must match the Python
version bundled with the installed FreeCAD. For the FreeCAD 1.1 installation
at the default path, that version is Python 3.11; the project-root virtual
environment may use an incompatible version.

Keep the development command running while using the viewer. Press Ctrl+C to
stop the frontend and any backend process started by the command. If another
backend is already healthy on port 5000, it is reused.

To run only the frontend, use `npm run dev:frontend`.
