# MatriQ

MatriQ is a web app for exploring datasets through statistical analysis and linear algebra. In its workspace, users can upload CSV or Excel files, manage variables and filters, create matrices and vectors, and run operations on their data. The operation catalog includes descriptive, inferential, correlation, multivariate, and regression statistics; aggregation; and matrix, vector, linear-system, decomposition, and transformation operations. Results are presented as numerical summaries, text, vectors, matrices, or tables, with interpretation notes where available.

The frontend is built with React 19, TypeScript, and Vite, with Tailwind CSS for styling. React Router handles page navigation, TanStack Query manages API data, Zustand holds UI state, Zod validates request data, and KaTeX renders mathematical notation.

The backend is a Python FastAPI service. Its REST routers and Pydantic schemas define the API, services coordinate dataset and operation workflows, and operation registries describe the available calculations while dedicated handlers perform them. The backend uses scientific Python libraries including NumPy, pandas, SciPy, scikit-learn, statsmodels, and Pingouin. Frontend services call the backend at the URL configured by `VITE_API_URL`. Resources are currently held in process-local in-memory stores, so they are not persisted across backend restarts.

## Project layout

- `frontend/src/components/` contains the landing page, workspace, and reusable interface components, implemented with React and TypeScript and styled with CSS. `src/services/` calls the API with the browser's `fetch`; `src/hooks/` uses TanStack Query for server data, `src/schemas/` uses Zod for validation, and `src/stores/` uses Zustand for client-side state.
- `backend/app/` contains the FastAPI application. `routers/` defines HTTP endpoints, while `schemas/` uses Pydantic for request and response models and organizes operation definitions and registries. `services/` coordinates domain workflows, and `services/operation_handlers/` runs the calculations with the scientific Python stack described above. `stores/` holds the current process-local resource state.
- `backend/app/storage/` is intended for possible future persistence-layer implementations. It includes a local-file storage helper, but resources are currently managed by the in-memory stores rather than persisted through this layer.
- `backend/tests/` contains AI-generated tests for backend behavior.

## Running locally

You will need Python and Node.js with npm installed. Start the backend and frontend in separate terminals. From the repository root, set up and run the backend:

```bash
cd backend
python -m venv .venv
# Activate the virtual environment: .venv\Scripts\Activate.ps1 (Windows PowerShell)
# or source .venv/bin/activate (macOS/Linux)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

In a second terminal, configure and start the frontend:

```bash
cd frontend
npm install
```

Set `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env.local`, then run `npm run dev` from the `frontend/` directory and open the local URL printed by Vite (usually `http://localhost:5173`). The backend hosted on Render may take 30+ seconds to respond after inactivity because its service instances spin down when idle.
