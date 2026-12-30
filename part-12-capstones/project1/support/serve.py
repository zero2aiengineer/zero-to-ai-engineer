"""python -m support.serve: run the assistant as a service (what the Dockerfile runs).
HOST and PORT come from the environment (default 127.0.0.1:8000); logs are JSON lines, redacted.
In this course ANTHROPIC_BASE_URL must point at the local stub (assistant.client() checks it)."""
import os
import uvicorn
from .api import make_app, setup_logging
from .assistant import Assistant
from .retrieve import Index


def main():
    setup_logging(os.environ.get("LOG_FILE"))
    app = make_app(Assistant(Index(size=2)))
    uvicorn.run(app, host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8000")),
                log_level="warning")


if __name__ == "__main__":
    main()
