import sentry_sdk
from nonebot.compat import model_dump
from nonebot.plugin import PluginMetadata
from nonebot import logger, get_driver, get_plugin_config

from .config import SENTRY_SDK_V3, Config

__plugin_meta__ = PluginMetadata(
    name="Sentry日志监控",
    description="使用Sentry监控机器人日志并处理报错",
    usage="在配置文件中填写Sentry DSN即可启用",
    type="application",
    homepage="https://github.com/nonebot/plugin-sentry",
    config=Config,
    supported_adapters=None,
)

driver = get_driver()
config = get_plugin_config(Config)


def init_sentry(config: Config):
    sentry_config = {key[7:]: value for key, value in model_dump(config).items()}
    if config.sentry_data_collection is None:
        sentry_config.pop("data_collection")
    if SENTRY_SDK_V3:
        # SDK 3 collects additional data by default. Keep collection limited
        # unless the user supplies an explicit policy.
        user_headers = ["forwarded", "-ip", "remote-", "via", "-user"]
        sentry_config.setdefault(
            "data_collection",
            {
                "user_info": False,
                "http_bodies": [],
                "graphql": {"document": False, "variables": False},
                "gen_ai": {"inputs": False, "outputs": False},
                "mcp": {"inputs": False, "outputs": False},
                "database_query_data": False,
                "queues": False,
                "stack_frame_variables": {"mode": "denylist"},
                "http_headers": {
                    "request": {"mode": "denylist", "terms": user_headers},
                },
                "cookies": {"mode": "denylist", "terms": user_headers},
                "url_query_params": {"mode": "denylist", "terms": user_headers},
            },
        )
    sentry_sdk.init(**sentry_config)


if config.sentry_dsn:
    init_sentry(config)
else:
    logger.warning("Sentry DSN not provided! Sentry plugin disabled!")
