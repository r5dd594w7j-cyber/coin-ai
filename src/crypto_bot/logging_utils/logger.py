 """Logging utilities built on top of Loguru."""

 from __future__ import annotations

 import sys
 from pathlib import Path
 from typing import Optional

 from loguru import logger


 def configure_logging(level: str = "INFO", log_dir: Optional[Path] = None) -> None:
     """Configure loguru logger outputs."""

     logger.remove()
     logger.add(sys.stdout, colorize=True, level=level, enqueue=True)

     if log_dir is not None:
         log_dir.mkdir(parents=True, exist_ok=True)
         logger.add(
             log_dir / "crypto_bot.log",
             rotation="10 MB",
             compression="zip",
             level=level,
             enqueue=True,
         )


 __all__ = ["logger", "configure_logging"]
