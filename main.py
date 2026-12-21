# default.
import logging

# local.
from app.constructor import Constructor


logging.basicConfig(
    filename='errors.log',
    level=logging.ERROR,
    format='%(asctime)s | %(levelname)s | %(filename)s:%(lineno)d | %(message)s',
    datefmt='%d/%m/%Y %H:%M:%S'
)


if __name__ == '__main__':
    constructor = Constructor()
    constructor.start()

