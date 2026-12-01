import logging


def setup_logger() -> logging.Logger:
    """Configure and return the application logger."""
    logger = logging.getLogger("app_logger")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        file_handler = logging.FileHandler("app.log", mode="a", encoding="utf-8")
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def main() -> None:
    logger = setup_logger()

    logger.info("Application started successfully.")
    logger.warning("This is a warning message.")
    logger.error("This is an error message.")

    print("Log entries have been written to app.log.")


if __name__ == "__main__":
    main()