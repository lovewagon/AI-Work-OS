from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "SKYDIVE AI OS"
    host: str = "127.0.0.1"
    port: int = 8765
    approval_required: bool = True
    screenshot_dir: str = "data/screenshots"
    audit_log: str = "data/audit.jsonl"
    vision_enabled: bool = False
    vision_base_url: str = "https://api.openai.com/v1"
    vision_model: str = "gpt-4o"
    vision_api_key: str = ""
    max_screenshot_bytes: int = 5_000_000
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SKYDIVE_", extra="ignore")

settings = Settings()
