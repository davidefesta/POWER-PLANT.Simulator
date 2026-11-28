import os
import sys
from pathlib import Path

import uvicorn

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)
sys.path.insert(0, str(BASE_DIR))

if __name__ == "__main__":
    uvicorn.run("server:app", host="127.0.0.1", port=8000)
