import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent

class Config:
    DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECRET_KEY = os.getenv('SECRET_KEY')

    STORAGE_DIR = BASE_DIR / "storage"
    INPUT_DIR = BASE_DIR.parent / "input"

# Automatically create the input directory (if it does not exist)
Config.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
Config.INPUT_DIR.mkdir(parents=True, exist_ok=True)