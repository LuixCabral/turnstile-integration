from contextlib import asynccontextmanager

from fastapi import FastAPI

from Components.Worker import ETLWorker, WorkerState
from config import AppConfig, ConfigError


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    try:
        config = AppConfig.from_env()
        worker = ETLWorker(config, state=app_instance.state.worker_state)
        app_instance.state.worker = worker
        await worker.start()
    except ConfigError as error:
        app_instance.state.worker_state.record_error(error)
    except Exception as error:
        app_instance.state.worker_state.record_error(error)

    try:
        yield
    finally:
        worker = getattr(app_instance.state, "worker", None)
        if worker:
            await worker.stop()


app = FastAPI(title="Turnstile Integration API", lifespan=lifespan)


app.state.worker_state = WorkerState()


@app.get("/health")
def health_check():
    worker_state = app.state.worker_state.as_dict()

    return {
        "status": "ok",
        "service": "turnstile-integration-api",
        **worker_state,
    }
