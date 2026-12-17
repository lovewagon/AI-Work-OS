from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "SKYDIVE AI OS"
    host: str = "127.0.0.1"
    port: int = 8765
    approval_required: bool = True
    screenshot_dir: str = "data/screenshots"
    audit_log: str = "data/audit.jsonl"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
