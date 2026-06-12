import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# 项目根目录(xhs_analytics 的父目录)
BASE_DIR = Path(__file__).parent.parent

# 登录凭据等敏感文件默认放在 secrets/ 下
SECRETS_DIR = BASE_DIR / "secrets"
SECRETS_DIR.mkdir(parents=True, exist_ok=True)

COOKIES_FILE = Path(os.getenv("COOKIES_FILE", SECRETS_DIR / "cookies.json"))
LOCAL_STORAGE_FILE = Path(os.getenv("LOCAL_STORAGE_FILE", SECRETS_DIR / "local_storage.json"))
WWW_COOKIES_FILE = Path(os.getenv("WWW_COOKIES_FILE", SECRETS_DIR / "www_cookies.json"))
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
REQUEST_INTERVAL = float(os.getenv("REQUEST_INTERVAL", "2"))

# 数据输出目录(不要保存到根目录)
DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 小红书关键 URL
XHS_CREATOR_URL = "https://creator.xiaohongshu.com/"
XHS_LOGIN_URL = "https://creator.xiaohongshu.com/login"
XHS_WWW_URL = "https://www.xiaohongshu.com"
XHS_WWW_LOGIN_URL = "https://www.xiaohongshu.com/login"
XHS_POSTED_NOTES_URL = "https://creator.xiaohongshu.com/api/note/user/posted"
