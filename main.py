from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
# from core.database import engine
from core.config import settings
from api.auth import router as auth_router
from api.workspaces import router as workspaces_router
from api.admin import router as admin_router
from api.meeting_rooms import router as meeting_room_router
from api.booking import router as booking
from fastapi import Request
from fastapi.responses import JSONResponse
import logging


# __________ Lifespan __________

@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup — выполняется при старте
    print(f"Starting {settings.APP_NAME}")
    yield
    # shutdown — выполняется при остановке
    print("Shutting down...")


# __________ App __________

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)


# __________ CORS __________

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# __________ Роутеры __________

app.include_router(auth_router)
app.include_router(workspaces_router)
app.include_router(meeting_room_router)
app.include_router(admin_router)
app.include_router(booking)

# __________ Логгер __________

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.info(f"{request.method} {request.url} - {exc.status_code}: {exc.detail}")
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

# __________ Запуск __________


main = FastAPI()

if __name__ == "__main__":
    main()