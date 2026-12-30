
from fastapi import FastAPI

app = FastAPI(
    title="CodeMind AI",
    description="Intelligent Codebase RAG Assistant",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "CodeMind AI",
    }
