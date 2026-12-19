import logging, json
from pydantic import BaseModel, ConfigDict, HttpUrl, Secret, SecretStr

log = logging.getLogger(__name__)


class WebhookConfig(BaseModel):
    url: Secret[HttpUrl]


class SmtpConfig(BaseModel):
    host: str
    port: int = 465
    username: str | None = None
    password: SecretStr | None = None
    sender: str
    receiver: str


class AppConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    check_interval_seconds: int = 30
    ping_target: str
    tz: str = "Australia/Melbourne"

    webhook: WebhookConfig | None = None
    @property
    def webhook_enabled(self) -> bool:
        return self.smtp is not None

    smtp: SmtpConfig | None = None
    @property
    def email_enabled(self) -> bool:
        return self.smtp is not None

_settings: AppConfig | None = None

def init_config(path: str = "config.json") -> AppConfig:
    global _settings

    try:
        with open(path, "r", encoding="utf-8") as file:
            _settings = AppConfig(**json.load(file))

    except FileNotFoundError:
        print("The file could not be found.")

    except json.JSONDecodeError as e:
        print(f"Invalid JSON syntax at line {e.lineno}, column {e.colno}: {e.msg}")

    return _settings

def get_config() -> AppConfig:
    if _settings is None:
        msg = "Config accessed before initialisation"
        log.error(msg)
        raise RuntimeError(msg)
    return _settings
