from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    app_name: str = "麻醉科围术期智能辅助决策系统API"
    app_version: str = "1.0.0"
    
    storage_path: str = "./storage/files"
    max_file_size: int = 50 * 1024 * 1024
    max_total_size: int = 300 * 1024 * 1024
    
    module1_url: str = "http://localhost:8001/parse"
    module1_timeout: int = 300
    
    module2_url: str = "http://localhost:8002/analyze"
    module2_timeout: int = 300

    module3_timeout: int = 300
    module4_timeout: int = 300
    module5_timeout: int = 300
    
    cors_origins: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    
    log_level: str = "INFO"
    log_file: str = "./logs/app.log"
    
    class Config:
        env_file = ".env"

settings = Settings()
