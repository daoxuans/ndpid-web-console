"""Application configuration."""

import os
from dataclasses import dataclass, field


@dataclass
class Settings:
    collector_socket: str = field(
        default_factory=lambda: os.getenv(
            "COLLECTOR_SOCKET", "/tmp/ndpid-distributor.sock"
        )
    )
    host: str = field(default_factory=lambda: os.getenv("HOST", "0.0.0.0"))
    port: int = field(default_factory=lambda: int(os.getenv("PORT", "8000")))
    ndpisrvd_py: str = field(
        default_factory=lambda: os.getenv(
            "NDPISRVD_PY", "/opt/nDPId/dependencies/nDPIsrvd.py"
        )
    )
    snapshot_interval: float = field(
        default_factory=lambda: float(os.getenv("SNAPSHOT_INTERVAL", "1.0"))
    )
    max_recent_flows: int = field(
        default_factory=lambda: int(os.getenv("MAX_RECENT_FLOWS", "200"))
    )
    data_dir: str = field(
        default_factory=lambda: os.getenv(
            "DATA_DIR", "/opt/ndpid-web-console/data"
        )
    )


settings = Settings()
