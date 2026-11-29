"""Configuration for the local AquaLife Streamlit application."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    mysql_url: str
    mongodb_url: str

    @classmethod
    def from_env(cls) -> "AppConfig":
        return cls(
            mysql_url=os.getenv(
                "MYSQL_URL",
                "mysql://aqualife_user:aqualife_pass@127.0.0.1:3306/AquaLife",
            ),
            mongodb_url=os.getenv(
                "MONGODB_URL",
                "mongodb://admin:password@127.0.0.1:27017/AquaLifeDocs?authSource=admin",
            ),
        )
