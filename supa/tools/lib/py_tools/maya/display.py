import logging
import maya.cmds
from supa.tools.lib.py_tools.pipe import user_prefs
# reload(user_prefs)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)
SPACE = ' ' * 4


def supa_colors():
    colors = [
        ("grey", (0.50, 0.50, 0.50)),
        ("black", (0.00, 0.00, 0.00)),
        ("dark grey", (0.25, 0.25, 0.25)),
        ("light grey", (0.50, 0.50, 0.50)),
        ("dark red", (0.61, 0.00, 0.16)),
        ("dark blue", (0.00, 0.02, 0.38)),
        ("blue", (0.00, 0.00, 1.00)),
        ("dark green", (0.00, 0.27, 0.10)),
        ("dark purple", (0.15, 0.00, 0.26)),
        ("fuchsia", (0.78, 0.00, 0.78)),
        ("brown", (0.54, 0.28, 0.20)),
        ("dark brown", (0.25, 0.14, 0.12)),
        ("brown red", (0.60, 0.15, 0.00)),
        ("red", (1.00, 0.00, 0.00)),
        ("green", (0.00, 1.00, 0.00)),
        ("fade blue", (0.00, 0.25, 0.60)),
        ("white", (1.00, 1.00, 1.00)),
        ("yellow", (1.00, 1.00, 0.00)),
        ("light blue", (0.39, 0.86, 1.00)),
        ("light green", (0.26, 1.00, 0.64)),
        ("pink", (1.00, 0.69, 0.69)),
        ("orange", (0.89, 0.67, 0.47)),
        ("light yellow", (1.00, 1.00, 0.39)),
        ("fade green", (0.00, 0.60, 0.33)),
        ("light brown", (0.63, 0.42, 0.19)),
        ("kaki", (0.62, 0.63, 0.19)),
        ("grass green", (0.41, 0.63, 0.19)),
        ("blue green", (0.19, 0.63, 0.36)),
        ("turquoise", (0.19, 0.63, 0.63)),
        ("light fade blue", (0.19, 0.40, 0.63)),
        ("purple", (0.43, 0.19, 0.63)),
        ("mauve", (0.63, 0.19, 0.42)),
    ]
    return colors

def sorted_colors():
    import collections
    import operator

    my_dict = {
        'a': 1,
        'b': 2,
        'c': 3,
        'd': 10,
        'e': 20,
        'f': 0,
        'g': 100,
        'h': 3,
    }

    items_list = my_dict.items()
    items_list.sort(reverse=True)
    print items_list

    sorted_x = sorted(my_dict.items(), key=operator.itemgetter(1))
    print sorted_x
    for color in supa_colors():
        print color


def get_color_index(queried_color):
    colors = supa_colors()
    index = None
    for color, rgb in colors:
        if queried_color == color:
            index = colors.index((color, rgb))
    return index


def get_color_name_from_index(queried_index):
    if not queried_index:
        return None
    colors = supa_colors()
    color_name, rgb = colors[queried_index]
    return color_name


def get_rgb_code_from_index(queried_index):
    if not queried_index:
        return None
    colors = supa_colors()
    color_name, rgb_code = colors[queried_index]
    return rgb_code


def get_viewport_visiblity(items, mode=0):
    logging.debug('items: {}'.format(items))
    for item in items:
        logging.debug('{}{}'.format(SPACE, item))

    visible_items = []
    invisible_items = []
    invisible_ancestors = []

    for item in items:
        logging.debug('looking for item({}) long name...'.format(item))
        long_name = maya.cmds.ls(item, long=True)[0]
        logging.debug('long_name: {}'.format(long_name))
        visible = maya.cmds.getAttr('{}.v'.format(long_name))
        if maya.cmds.objectType(item) == 'joint':
            if maya.cmds.getAttr("{}.drawStyle".format(item)):
                visible = False
        if visible:
            ancestors = long_name.split('|')
            if ancestors:
                logging.debug('ancestors:')
                for ancestor in ancestors:
                    logging.debug(ancestor)
                    if ancestor in invisible_ancestors:
                        visible = False
                        logging.debug(
                            '{}ancestors {} is already declared as invisible'
                            .format(SPACE, ancestor))
                        if item not in invisible_items:
                            invisible_items.append(item)
                    else:
                        if maya.cmds.objExists(ancestor):
                            logging.debug(
                                "Checking ancestor {}'s visiblity..."
                                .format(ancestor))
                            attr = '{}.v'.format(ancestor)
                            if not maya.cmds.getAttr(attr):
                                logging.debug(
                                    "{}visiblity is off".format(SPACE))
                                visible = False
                                logging.debug(
                                    '{}Adding it to the list...'
                                    .format(SPACE))
                                if ancestor not in invisible_ancestors:
                                    invisible_ancestors.append(ancestor)
                                    logging.debug(
                                        '{}ancestors {} has been added to the'
                                        'invisible_ancestors list'
                                        .format(SPACE, ancestor))
                                else:
                                    logging.debug(
                                        '{}ancestor {} is already in the list.'
                                        .format(SPACE, ancestor))

        if visible:
            if item not in visible_items:
                visible_items.append(item)
        else:
            if item not in invisible_items:
                invisible_items.append(item)

    logging.debug('\n')
    logging.debug('invisible_items:')
    for invisible_item in invisible_items:
        logging.debug('{}{}'.format(SPACE, invisible_item))

    logging.debug('invisible_ancestors:')
    for invisible_ancestor in invisible_ancestors:
        logging.debug('{}{}'.format(SPACE, invisible_ancestor))

    logging.debug('visible_items:')
    for visible_item in visible_items:
        logging.debug('{}{}'.format(SPACE, visible_item))

    logging.debug(
        'visible_items: {}/{} .'.format(len(visible_items), len(items)))
    if mode == 0:
        return visible_items
    elif mode == 1:
        return invisible_items
    elif mode == 2:
        return invisible_ancestors


def get_index_color(item):
    if not maya.cmds.objExists(item):
        LOGGER.warning('item does not exist')
        return None

    color_index = None
    if maya.cmds.getAttr('{}.overrideEnabled'.format(item)):
        color_index = maya.cmds.getAttr(
            '{}.overrideColor'.format(item))
    return color_index


def get_color(item):
    '''
        Returns the first color found in the transform, and if none,
        on the first coloured shape
    '''
    shapes = maya.cmds.listRelatives(item, shapes=True, fullPath=True)
    if maya.cmds.getAttr('.'.join([item, 'overrideEnabled'])):
        return maya.cmds.getAttr('.'.join([item, 'overrideColor']))
    else:
        for shape in shapes:
            if maya.cmds.getAttr('.'.join([shape, 'overrideEnabled'])):
                return maya.cmds.getAttr('.'.join([shape, 'overrideColor']))


def get_color_targets(item):
    logging.debug('item: {}'.format(item))
    if not maya.cmds.objExists(item):
        msg = "Item '{}' does not exist.'".format(item)
        logging.error(msg)
        raise RuntimeError(msg)

    shapes = maya.cmds.listRelatives(item, shapes=True, fullPath=True)

    if shapes:
        color_targets = list(shapes)
    else:
        color_targets = [item]
    return color_targets


def set_color_index(item, color_index):
    if color_index:
        settings = (('overrideEnabled', 1), ('overrideColor', color_index))
        for attr_name, value in settings:
            attr = '.'.join([item, attr_name])
            logging.debug(
                'Setting attr {} value to {}...'.format(attr, value))
            maya.cmds.setAttr(attr, value)
    else:
        LOGGER.warning(
            'Given color_index is {} and override will be disabled'.format(
                color_index))


def set_color(item, color):
    color_targets = get_color_targets(item)

    for target in color_targets:
        color_index = get_color_index(color)
        set_color_index(target, color_index)


def set_auto_color(items):
    maya.cmds.undoInfo(openChunk=True)

    for item in items:
        side = item.split('|')[-1].split('_')[0]
        logging.debug('side: {}'.format(side))
        if side in 'lrc':
            if side == 'l':
                set_color(item, 'blue')
            elif side == 'r':
                set_color(item, 'red')
            else:
                if '_root_' in item or '_head_' in item:
                    set_color(item, 'green')
                else:
                    set_color(item, 'yellow')

    maya.cmds.undoInfo(closeChunk=True)
