import os
import aiofiles
import PyPDF2
import pdfplumber
from core.config import settings
import logging

logger = logging.getLogger(__name__)

class FileService:
    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIRECTORY
        os.makedirs(self.upload_dir, exist_ok=True)
    
    async def save_file(self, content: bytes, filename: str) -> str:
        file_path = os.path.join(self.upload_dir, filename)
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        return file_path
    
    async def extract_text(self, file_path: str) -> str:
        try:
            # Try pdfplumber first
            with pdfplumber.open(file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                
                if text.strip():
                    return text.strip()
            
            # Fallback to PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text.strip()
                
        except Exception as e:
            logger.error(f"Failed to extract text from {file_path}: {str(e)}")
            raise Exception(f"PDF parsing failed: {str(e)}")