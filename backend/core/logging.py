import sys

from loguru import logger

logger.remove()

logger.level("DEBUG", color="<blue>")
logger.level("INFO", color="<green>")
logger.level("WARNING", color="<yellow>")
logger.level("ERROR", color="<red>")
logger.level("CRITICAL", color="<bold red>")

logger.add(
    sink=sys.stdout,
    level="INFO",
    format=(
        "<level>[{time:YYYY-MM-DD HH:mm:ss ZZ}]</level>"
        "<level>[{level: <8}]</level>"
        "<level>[{name}</level>:<level>{function}</level>:<level>{line}]</level>"
        "<level>[{message}]</level>"
    ),
    colorize=True,
    enqueue=True,
)
