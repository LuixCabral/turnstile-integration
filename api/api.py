from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, status
from pydantic import BaseModel, Field


app = FastAPI(title="Turnstile Integration API")


app.state.started_at = datetime.now(timezone.utc)
app.state.last_received_at = None
app.state.last_batch_size = 0
app.state.total_received = 0


class AccessLog(BaseModel):
    Documento: Optional[str] = None
    Perfil: Optional[int] = None
    Codigo: int
    Cartao: Optional[str] = None
    DataHora: datetime


class AccessLogPayload(BaseModel):
    logs: list[AccessLog] = Field(default_factory=list)


@app.get("/health")
def health_check():
    
    return {
        "status": "ok",
        "service": "turnstile-integration-api",
        "started_at": app.state.started_at,
        "last_received_at": app.state.last_received_at,
        "last_batch_size": app.state.last_batch_size,
        "total_received": app.state.total_received,
    }

#Mock endpoint
@app.post("/logs", status_code=status.HTTP_201_CREATED)
def receive_logs(payload: AccessLogPayload):
    received = len(payload.logs)

    app.state.last_received_at = datetime.now(timezone.utc)
    app.state.last_batch_size = received
    app.state.total_received += received
    print(f"Received {received} logs from extractor.")
    return {"received": received}
