import os
import logging
import maya.cmds
from supa.tools.lib.py_tools.pipe import tools

# reload(tools)

SPACE = ' ' * 4


def assign_proper_map():
    logger = logging.getLogger('assign_proper_map')
    logger.setLevel(logging.DEBUG)

    # Get current asset
    current_asset = tools.get_scene_info('asset')
    logger.debug('current_asset: {}'.format(current_asset))

    path = os.path.join(
        'P:', os.path.sep, 'KABARET_PROJECTS', 'Krema', 'WORK', 'banks',
        'Bank', 'CHARS', current_asset, 'shad_render', 'maps', 'color.jpg')
    maya.cmds.setAttr('body_color_file.fileTextureName', path, type='string')
