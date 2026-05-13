import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


class Config(BaseModel):
    api_base_url: str = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
    api_key: str = os.getenv("API_KEY", "")
    default_model: str = os.getenv("DEFAULT_MODEL", "gpt-4o")
    search_api_key: str = os.getenv("SEARCH_API_KEY", "")
    max_retries: int = 3
    request_timeout: int = 120
    output_dir: Path = ROOT / "outputs"

    @property
    def headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }


config = Config()
config.output_dir.mkdir(exist_ok=True)
