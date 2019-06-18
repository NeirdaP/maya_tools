


def clean_item(item):
    logger = logging.getLogger('clean_item')
    logger.setLevel(logging.DEBUG)


def clean_items(items):
    for item in items:
        clean_item(item)
