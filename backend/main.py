from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os

from config import settings
from api.files import router as files_router
from api.training import router as training_router
from api.management import router as management_router

if not os.path.exists("logs"):
    os.makedirs("logs")

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(settings.log_file, encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="麻醉科围术期智能辅助决策系统后端API服务"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(files_router, prefix="/api/v1")
app.include_router(training_router, prefix="/api/v1")
app.include_router(management_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "麻醉科围术期智能辅助决策系统API",
        "version": settings.app_version,
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

logger.info(f"应用启动成功: {settings.app_name} v{settings.app_version}")
