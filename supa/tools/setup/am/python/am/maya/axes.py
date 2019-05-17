import logging
import maya.cmds


AXES = list('xyz')
CHANNELS = list('rgb')

NEG_AXES = ['-' + a for a in AXES]
ALL_AXES = AXES + NEG_AXES

AXES_VEC = []
NEG_AXES_VEC = []
for i, a in enumerate(AXES):
    str_repr = '{0:03b}'.format(4 >> i)
    axis = tuple([int(x) for x in list(str_repr)])
    neg_axis = tuple([x * -1 for x in axis])
    AXES_VEC.append(axis)
    NEG_AXES_VEC.append(neg_axis)

LOGGER = logging.getLogger('axes.py')
LOGGER.setLevel(logging.INFO)
LOGGER.debug('AXES_VEC: {}'.format(AXES_VEC))
LOGGER.debug('NEG_AXES_VEC: {}'.format(NEG_AXES_VEC))

ALL_AXES_VEC = AXES_VEC + NEG_AXES_VEC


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
        return ALL_AXES[ALL_AXES_VEC.index(vector_axis)]
    except Exception:
        raise ValueError(
            '{} is not a valid vector axis value'.format(vector_axis))


def get_axis_from_name(axis_name):
    try:
        return ALL_AXES_VEC[ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError('{} is not a valid axis name'.format(axis_name))
