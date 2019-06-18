from supa.tools.lib.py_tools.maya import scene



def clean_item(item):
    logger = logging.getLogger('clean_item')
    logger.setLevel(logging.DEBUG)


def clean_items(items):
    for item in items:
        clean_item(item)


def clean_scene():
    scene.delete_unused_nodes()
    scene.wipe_plugins()
