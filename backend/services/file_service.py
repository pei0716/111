import aiofiles
import os
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, List
from config import settings
from models.schemas import FileInfo

class FileStorageService:
    def __init__(self):
        configured_path = Path(settings.storage_path)
        if configured_path.is_absolute():
            self.storage_path = str(configured_path.resolve())
        else:
            backend_dir = Path(__file__).resolve().parent.parent
            self.storage_path = str((backend_dir / configured_path).resolve())
        self.file_metadata: Dict[str, Dict] = {}
        self._ensure_storage_dir()
    
    def _ensure_storage_dir(self):
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path, exist_ok=True)
    
    async def save_file(self, file_content: bytes, file_name: str, file_type: str) -> Dict:
        file_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        stored_file_name = f"{timestamp}_{file_name}"
        file_path = os.path.join(self.storage_path, stored_file_name)
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        file_size = len(file_content)
        upload_time = datetime.now()
        
        metadata = {
            'file_id': file_id,
            'file_name': file_name,
            'file_type': file_type,
            'file_size': file_size,
            'file_path': file_path,
            'upload_time': upload_time
        }
        
        self.file_metadata[file_id] = metadata
        
        return metadata
    
    def get_file_path(self, file_id: str) -> Optional[str]:
        metadata = self.file_metadata.get(file_id)
        if metadata:
            return metadata['file_path']
        return None
    
    def get_file_metadata(self, file_id: str) -> Optional[Dict]:
        return self.file_metadata.get(file_id)
    
    def delete_file(self, file_id: str) -> bool:
        metadata = self.file_metadata.get(file_id)
        if metadata:
            file_path = metadata['file_path']
            if os.path.exists(file_path):
                os.remove(file_path)
            del self.file_metadata[file_id]
            return True
        return False
    
    def list_files(self) -> List[FileInfo]:
        files = []
        for metadata in self.file_metadata.values():
            files.append(FileInfo(
                file_id=metadata['file_id'],
                file_name=metadata['file_name'],
                file_type=metadata['file_type'],
                file_size=metadata['file_size'],
                upload_time=metadata['upload_time']
            ))
        return files

file_storage_service = FileStorageService()
