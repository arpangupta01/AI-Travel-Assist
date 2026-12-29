import logging

from logging.handlers import RotatingFileHandler

from pathlib import Path

def configure_logging(level:str="INFO"):
    log_directory=Path("logs")
    
    log_directory.mkdir(parents=True,exist_ok=True)
    formatter = logging.Formatter(

        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )
    console_handler=logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    file_handler=RotatingFileHandler(
        filename=log_directory/"tripmate.log",
        maxBytes=5*1024*1024,
        backupCount=3,
        encoding="utf-8"
    )
    
    file_handler.setFormatter(formatter)
    logging.basicConfig(
        level=level.upper(),
        handlers=[console_handler,file_handler],
        force=True
    )
    # Avoid verbose HTTP logs containing request details.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    
    
    