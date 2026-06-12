import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent

COOKIES_FILE = Path(os.getenv("COOKIES_FILE", BASE_DIR / "cookies.json"))
LOCAL_STORAGE_FILE = Path(os.getenv("LOCAL_STORAGE_FILE", BASE_DIR / "local_storage.json"))
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
REQUEST_INTERVAL = float(os.getenv("REQUEST_INTERVAL", "2"))

# 小红书关键 URL
XHS_CREATOR_URL = "https://creator.xiaohongshu.com/"
XHS_LOGIN_URL = "https://creator.xiaohongshu.com/login"
XHS_POSTED_NOTES_URL = "https://creator.xiaohongshu.com/api/note/user/posted"
