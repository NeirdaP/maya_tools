import logging
import maya.cmds
from . import lib

LOGGER = logging.getLogger('axes.py')
LOGGER.setLevel(logging.INFO)
LOGGER.debug('AXES_VEC: {}'.format(lib.AXES_VEC))
LOGGER.debug('NEG_AXES_VEC: {}'.format(lib.NEG_AXES_VEC))


def hide_local_axes(item):
    if maya.cmds.toggle(item, la=True, q=True):
        maya.cmds.toggle(item, la=True)


def show_local_axes(item):
    if not maya.cmds.toggle(item, la=True, q=True):
        maya.cmds.toggle(item, la=True)


def hide_items_local_axes(items):
    for item in items:
        hide_local_axes(item)


def show_items_local_axes(items):
    for item in items:
        show_local_axes(item)


def get_axis_from_vector(vector_axis):
    try:
        return lib.ALL_AXES[lib.ALL_AXES_VEC.index(vector_axis)]
    except Exception:
        raise ValueError(
            '{} is not a valid vector axis value'.format(vector_axis))


def get_axis_from_name(axis_name):
    try:
        return lib.ALL_AXES_VEC[lib.ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError('{} is not a valid axis name'.format(axis_name))
