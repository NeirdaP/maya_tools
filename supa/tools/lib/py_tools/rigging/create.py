import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import lib
reload(lib)


def transform(transform_type, name='new_transform#'):
    pass


def shape(name='new_shape#'):
    pass


def item(transform_type=None, shape_type=None, name='new_item#'):
    if transform_type:
        if transform_type not in lib.TRANSFORM_TYPES:
            logger.info('Valid types are:'.format(valid_type))
            for type in lib.TRANSFORM_TYPES:
                logger.info('{}- {}'.format(valid_type))
            raise RuntimeError(
                "specified transform_type '{}' is not valid.".format(
                    transform_type))
    if shape_type:
        if shape_type not in lib.SHAPE_TYPES:
            logger.info()
            raise RuntimeError(
                "specified shape_type '{}' is not valid.".format(shape_type))
