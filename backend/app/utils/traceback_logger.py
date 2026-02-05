import traceback

from core.logging import logger


def log_exception_with_traceback(e: Exception, context: str = ""):
    tb_str = "".join(traceback.format_exception(type(e), e, e.__traceback__))
    logger.error(f"{context}\nException: {str(e)}\nTraceback:\n{tb_str}")
