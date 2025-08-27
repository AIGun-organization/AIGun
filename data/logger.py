import json
import logging
import time
from typing import Dict, Any
from colorama import init, Fore, Style
from typing_extensions import Annotated, Doc
import sys
from datetime import datetime
from zoneinfo import ZoneInfo


init()


class JSONFormatter(logging.Formatter):
    __COLORS__ = {
        logging.CRITICAL: Fore.RED,
        logging.ERROR: Fore.LIGHTRED_EX,
        logging.WARNING: Fore.YELLOW,
        logging.INFO: Fore.LIGHTGREEN_EX,
        logging.DEBUG: Fore.LIGHTBLUE_EX,
        logging.NOTSET: Fore.WHITE,
    }

    def __init__(
            self,
            use_color: Annotated[bool, Doc("color")] = True,
            ecosystem: Annotated[bool, Doc("env")] = False,
            index: Annotated[bool, Doc("loading env")] = False,
            datefmt: str | None = None
    ) -> None:
        self.use_color = use_color
        self.ecosystem = ecosystem
        self.index = index
        self.datefmt = datefmt

        fmt = '[%(name)s][%(levelname)s][%(asctime)s]%(message)s'
        super().__init__(fmt=fmt, datefmt=datefmt)

    def _build_prefix(self, record) -> str:

        parts = []
        if self.ecosystem:
            ecosystem_parts = [
                f"{record.processName}:{record.process}" if record.process else "",
                f"{record.threadName}:{record.thread}" if record.threadName else "",
                record.taskName or ""
            ]
            parts.append(f"[{'-'.join(filter(None, ecosystem_parts))}]")

        if self.index:
            parts.append(f"[{record.pathname}:{record.lineno}<{record.funcName}>]")

        return ''.join(parts)

    def format(self, record: logging.LogRecord) -> str:


        record.message = record.getMessage()
        record.asctime = self.formatTime(record, self.datefmt)
        levelname = record.levelname
        logger_name = record.name
        custom_datetime = str(datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])


        exc_text = ""
        if record.exc_info:
            exc_text = f"{self.formatException(record.exc_info)}"


        log_data: Dict[str, Any] = {
            "timestamp": int(time.time() * 1000),
            "datetime": custom_datetime,
            "name": logger_name,
            "level": levelname,
            "pathname": record.pathname,
            "lineno": record.lineno,
            "message": record.message,
            "args": record.args,
            "exc": exc_text
        }
        return json.dumps(log_data, ensure_ascii=False)



def create_logger(
        name: str,
        level: int = logging.INFO,
        index: bool = False,
        ecosystem: bool = False
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.propagate = False
    if logger.handlers:
        return logger
    console_handler = logging.StreamHandler(sys.stdout)

    console_handler.formatter = JSONFormatter(index=index, ecosystem=ecosystem)

    logger.addHandler(console_handler)
    logger.setLevel(level)
    return logger
