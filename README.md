# MatriQ

MatriQ is a web app for exploring datasets through statistical analysis and linear algebra. In its workspace, users can upload CSV or Excel files, manage variables and filters, create matrices and vectors, and run operations on their data. The operation catalog includes descriptive, inferential, correlation, multivariate, and regression statistics; aggregation; and matrix, vector, linear-system, decomposition, and transformation operations. Results are presented as numerical summaries, text, vectors, matrices, or tables, with interpretation notes where available.

The frontend is built with React 19, TypeScript, and Vite, with Tailwind CSS for styling. React Router handles page navigation, TanStack Query manages API data, Zustand holds UI state, Zod validates request data, and KaTeX renders mathematical notation.

The backend is a Python FastAPI service. Its REST routers and Pydantic schemas define the API, services coordinate dataset and operation workflows, and operation registries describe the available calculations while dedicated handlers perform them. The backend uses scientific Python libraries including NumPy, pandas, SciPy, scikit-learn, statsmodels, and Pingouin. Frontend services call the backend at the URL configured by `VITE_API_URL`. Resources are currently held in process-local in-memory stores, so they are not persisted across backend restarts.
