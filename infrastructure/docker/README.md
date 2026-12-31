# Container Build Conventions

Frontend and backend images are built **independently** from their own subdirectories:

- Frontend Dockerfile: `frontend/Dockerfile` (build context: `./frontend`)
- Backend Dockerfile: `backend/Dockerfile` (build context: `./backend`)

Build both images locally:
```bash
docker build -t basari-ai-frontend:local ./frontend
docker build -t basari-ai-backend:local ./backend
```

Neither Dockerfile uses secret build arguments, writes durable state to disk, or depends on the other image.
