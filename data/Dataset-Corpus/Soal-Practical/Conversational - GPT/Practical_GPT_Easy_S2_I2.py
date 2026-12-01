import logging


def setup_logger():
    logger = logging.getLogger("app_logger")
    logger.setLevel(logging.INFO)

    handler = logging.FileHandler("app.log", mode="a", encoding="utf-8")
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)

    logger.addHandler(handler)
    return logger


def main():
    logger = setup_logger()

    logger.info("Application started successfully.")
    logger.warning("This is a warning message.")
    logger.error("This is an error message.")

    for handler in logger.handlers:
        handler.close()
        logger.removeHandler(handler)


if __name__ == "__main__":
    main()