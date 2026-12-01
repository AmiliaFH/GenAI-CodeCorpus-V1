import logging


def setup_logger():
    logger = logging.getLogger("AppLogger")
    logger.setLevel(logging.INFO)

    file_handler = logging.FileHandler("app.log", mode="a", encoding="utf-8")
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def main():
    logger = setup_logger()

    logger.info("Application started successfully.")
    logger.warning("This is a warning message.")
    logger.error("This is an error message.")

    print("Log entries have been written to app.log.")


if __name__ == "__main__":
    main()