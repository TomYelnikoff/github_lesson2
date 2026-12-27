# Task list

A simple task list built with React, Python's standard library, and SQLite. Add a task and use its checkbox to mark it done or not done.

## Run locally

Install Node.js and Python 3, then open two terminals in this folder:

1. Start the API: `python server.py`
2. Install the frontend dependencies: `npm install`
3. Start the frontend: `npm run dev`
4. Open the local address printed by Vite (usually http://localhost:5173).

Tasks are stored in `tasks.db` in this folder. The server listens only on this computer; the app has no accounts or multi-user access.

For a single-server build, run `npm run build`, start `python server.py`, and open http://127.0.0.1:8000.

Run the API tests with `python -m unittest`.
For the pytest unit tests, install the development dependencies with
`python -m pip install -r requirements-dev.txt`, then run `python -m pytest -v tests`.

The GitHub Actions CI workflow runs the Python tests and builds the frontend on pushes to `main`.
