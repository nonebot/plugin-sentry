from logging import ERROR
from typing import Any, Optional

from nonebot import get_driver
from pydantic import Field, BaseModel
from sentry_sdk.integrations import Integration
from nonebot.compat import PYDANTIC_V2, ConfigDict
from sentry_sdk.integrations.loguru import LoguruIntegration

from .compat import model_validator

driver = get_driver()


class Config(BaseModel):
    sentry_dsn: Optional[str] = None
    sentry_environment: str = driver.env
    sentry_data_collection: Optional[dict[str, Any]] = None
    sentry_integrations: list[Integration] = Field(
        default_factory=lambda: [LoguruIntegration(level=None, event_level=ERROR)]
    )

    # [FIXED] https://github.com/getsentry/sentry-python/issues/653
    # sentry_default_integrations: bool = False

    if PYDANTIC_V2:
        model_config = ConfigDict(extra="allow", arbitrary_types_allowed=True)
    else:

        class Config:
            extra = "allow"
            arbitrary_types_allowed = True

    @model_validator(mode="before")
    @classmethod
    def filter_sentry_configs(cls, values: dict[str, Any]):
        return {
            key: value for key, value in values.items() if key.startswith("sentry_")
        }
