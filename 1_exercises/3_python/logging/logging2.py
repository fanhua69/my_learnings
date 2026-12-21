import logging

# Create and configure logger:
LOG_FORMAT="%(levelname)-10s %(asctime)s - %(message)s"
logging.basicConfig(filename="logging2.txt",
                    level = logging.DEBUG,
                    format = LOG_FORMAT,
                    filemode='w')

logger = logging.getLogger()

logger.info("Our SECOND message")
logger.debug("Debug information")
logger.warning("warning information")
logger.error("error informaion")
