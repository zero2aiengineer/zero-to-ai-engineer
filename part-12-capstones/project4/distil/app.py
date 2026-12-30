"""ASGI entry point for a container (Dockerfile): uvicorn distil.app:app. Loads the shipped router from models/.
The service talks to the large model only through ANTHROPIC_BASE_URL (in this course: the local stub)."""
from .serve import load_router, make_app
app = make_app(*load_router())
