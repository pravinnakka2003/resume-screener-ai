import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from backend.app.config import settings
from backend.app.api.endpoints import router as api_router

app = FastAPI(
    title=settings.APP_NAME,
    description="An AI-powered document parser and candidate screening dashboard.",
    version="1.0.0",
    debug=settings.DEBUG
)

# CORS Middleware for cross-origin local testing if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API endpoints router
app.include_router(api_router, prefix="/api")

# Static assets serving logic
frontend_path = settings.BASE_DIR / "frontend"
css_path = frontend_path / "css"
js_path = frontend_path / "js"

# Create directories if they do not exist
css_path.mkdir(parents=True, exist_ok=True)
js_path.mkdir(parents=True, exist_ok=True)

# Mount static asset folders
app.mount("/css", StaticFiles(directory=str(css_path)), name="css")
app.mount("/js", StaticFiles(directory=str(js_path)), name="js")

# Serve the SPA main page at root index
@app.get("/")
async def serve_index():
    index_file = frontend_path / "index.html"
    if not index_file.exists():
        # Fallback dummy page until frontend files are fully written
        return {"status": "online", "message": "FastAPI is running! Write frontend/index.html to display UI."}
    return FileResponse(str(index_file))

# Global startup verification hooks
@app.on_event("startup")
async def startup_event():
    # Print welcome log
    print("=" * 60)
    print(f" {settings.APP_NAME} starting up ")
    print("=" * 60)
    print(f"Server is running on: http://127.0.0.1:8000")
    print(f"API Documentation available on: http://127.0.0.1:8000/docs")
    print("=" * 60)

if __name__ == "__main__":
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
