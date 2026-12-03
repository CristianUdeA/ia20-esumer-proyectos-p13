"""Punto de entrada de la API local PQRS."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.requests import Request
from fastapi.responses import JSONResponse

from app.api.seguridad import valid_api_key
from pqrs_local.api.routes import router
from pqrs_local.api.routes import safe_http_error, safe_validation_error
from pqrs_local.services.ml_classifier import ModelUnavailableError, load_model


@asynccontextmanager
async def lifespan(application: FastAPI):
    try:
        load_model()
        application.state.classifier_status = "ready"
    except ModelUnavailableError:
        application.state.classifier_status = "unavailable"
    yield


app = FastAPI(
    title="PQRS local - clasificación y borradores",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)
app.add_exception_handler(RequestValidationError, safe_validation_error)
app.add_exception_handler(HTTPException, safe_http_error)


@app.middleware("http")
async def optional_local_api_key(request: Request, call_next):
    if request.url.path != "/salud" and not valid_api_key(
        request.headers.get("X-API-Key")
    ):
        return JSONResponse(
            status_code=401,
            content={"code": "unauthorized", "message": "API key requerida."},
        )
    return await call_next(request)
