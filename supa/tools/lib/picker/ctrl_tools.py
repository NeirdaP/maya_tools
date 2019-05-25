import logging
# import math
# import numpy
# from scipy.spatial.distance import cdist
from supa.tools.lib.py_tools.maya import bounding_boxes, display, name, scene,
from supa.tools.lib.py_tools.maya import selection, shapes

reload(bounding_boxes)
reload(display)
reload(name)
reload(scene)
reload(shapes)
reload(selection)


SPACE = ' ' * 4


def get_controllers(asset=None, prefix='', suffix='_anim'):
    '''
    Method that loads every controller from the selected asset, or from
    the entire scene if no asset was set
    '''
    logger = logging.getLogger('get_controllers')
    logger.setLevel(logging.DEBUG)

    logger.debug('asset: {}'.format(asset))
    controllers = []
    pattern = '{}*{}'.format(prefix, suffix)
    if asset:
        pattern = '{}:{}'.format(asset, pattern)

    logger.debug('pattern: {}'.format(pattern))
    controllers = name.get_items_from_name_pattern(pattern)

    return controllers


def sort_by_tokens_amount(items):
    logger = logging.getLogger('sort_by_tokens_amount')
    logger.setLevel(logging.INFO)
    tokens_dict = {}
    for item in items:
        tokens = item.split('_')
        tokens_dict[item] = len(tokens)

    sorted_dict = sorted(
        tokens_dict.iteritems(), key=lambda (k, v): (v, k), reverse=True)
    logger.debug('sorted_dict:')
    sorted_list = []
    for key, value in sorted_dict:
        logger.debug("{}- {}: {}".format(SPACE, key, value))
        sorted_list.append(key)

    logger.debug('sorted_list ({}):'.format(len(sorted_list)))
    for item in sorted_list:
        logger.debug('{}- {}'.format(SPACE, item))
    return sorted_list


def get_best_group_from_name(
        name, controllers, used_controllers=[], allow_full_group=False):
    logger = logging.getLogger('get_best_group_from_name')
    logger.setLevel(logging.INFO)

    logger.debug('{}name: {}'.format(SPACE, name))
    tokens = name.split('_')
    best_group = []
    exceptions = ('c', 'l', 'r', 'C', 'L', 'R')
    for t in range(-len(tokens), 0):
        pattern = '_'.join(tokens[:-t])
        if pattern not in exceptions:
            logger.debug('{}pattern: {}'.format(SPACE * 2, pattern))
            members_found = []
            for controller in controllers:
                if controller.startswith(pattern) and \
                        controller not in used_controllers:
                    members_found.append(controller)

            if members_found:
                members_found.sort()
                logger.debug(
                    "{}Found '{}' members for pattern '{}'"
                    .format(SPACE * 3, len(members_found), pattern))
                if not best_group:
                    best_group = members_found
                else:
                    tot_amnt = len(controllers)
                    m_amnt = len(members_found)
                    if m_amnt > len(best_group):
                        if not allow_full_group and m_amnt < tot_amnt:
                            logger.debug(
                                '{}A better group with {} members has been '
                                'found from pattern {}'.format(
                                    SPACE * 4, len(members_found), pattern))
                            best_group = list(members_found)
                        elif allow_full_group:
                            logger.debug(
                                '{}A better group has been found from pattern '
                                '{}'.format(
                                    SPACE * 4, len(members_found), pattern))
                            best_group = list(members_found)
    used_controllers = used_controllers + best_group
    return best_group, used_controllers


def convert_to_index_groups(controllers, controllers_groups):
    indexes_groups = []
    for group in controllers_groups:
        indexes_group = []
        for controller in group:
            controller_index = controllers.index(controller)
            indexes_group.append(controller_index)
        indexes_groups.append(indexes_group)
    return indexes_groups


def get_space_info(controllers, return_bbox=False, ignore_z=True):
    bbox = bounding_boxes.get_items_bounding_box(controllers)
    size_x = bbox[3] - bbox[0]
    size_y = bbox[4] - bbox[1]
    size_z = bbox[5] - bbox[2]
    center_x = bbox[0] + size_x * .5
    center_y = bbox[1] + size_y * .5
    center_z = bbox[2] + size_z * .5

    if return_bbox:
        return bbox
    else:
        if ignore_z:
            return center_x, center_y
        else:
            return center_x, center_y, center_z


def get_group_direction(controllers, group_members):
    logger = logging.getLogger('get_group_direction')
    logger.setLevel(logging.INFO)

    # Get item centers
    item_centers = []
    for member_index in group_members:
        # get controller's name
        controller = controllers[member_index]

        # get controller's center
        item_centers.append(get_space_info([controller], ignore_z=False))

    # Get directions from item_centers
    directions = []
    for i, item_center in enumerate(item_centers):
        couple_direction = [0, 0]
        logger.debug('i: {}'.format(i))
        j = i + 1
        logger.debug('j: {}'.format(j))
        logger.debug('item_center: {}'.format(item_center))
        if i:
            greater_value = 0
            greater_index = 0
            for axis in range(3):
                logger.debug('axis: {}'.format(axis))
                logger.debug('i: {}'.format(i))
                value = item_centers[i - 1][axis] - item_center[axis]
                abs_value = abs(value)
                if abs_value > greater_value:
                    greater_value = abs_value
                    greater_index = axis
                    sign = value / abs_value

            # If group's direction is along the Z axis, then override it with
            # Y axis
            if greater_index > 1:
                greater_index = 1
            couple_direction[greater_index] = int(sign * 1)
            directions.append(tuple(couple_direction))

    # Return the first non null direction
    for direction in directions:
        if direction != (0, 0):
            return couple_direction

    return (0, 0)


def get_groups_directions(controllers, controllers_groups):
    groups_directions = []
    for controllers_group in controllers_groups:
        direction = get_group_direction(controllers, controllers_group)
        groups_directions.append(direction)
    return groups_directions


def get_controllers_bbox(controllers):
    # Wrap function
    return bounding_boxes.get_items_bounding_box(controllers)


def check_controllers_groups(controllers, controllers_groups):
    logger = logging.getLogger('check_controllers_groups')
    logger.setLevel(logging.INFO)

    controllers_amount = len(controllers)
    logger.debug(
        '{} controllers to order into groups.'.format(controllers_amount))

    logger.debug('')
    logger.debug('controllers_groups:')
    classified_controllers = 0
    fail = False
    for controllers_group in controllers_groups:
        members_amount = len(controllers_group)
        logger.debug(
            '{}- ({}){}'.format(SPACE, members_amount, controllers_group))
        classified_controllers += members_amount
    logger.debug(
        'classified_controllers: {}/{}'
        .format(classified_controllers, controllers_amount))
    if classified_controllers > controllers_amount:
        fail = True

    # Get controllers_occurences
    controllers_occurences = {}
    for controller in controllers:
        controllers_occurences[controller] = 0
        for controllers_group in controllers_groups:
            if controller in controllers_group:
                controllers_occurences[controller] += 1

    logger.debug('')
    logger.debug('controllers_occurences:')
    for controller, occurences in controllers_occurences.iteritems():
        if occurences > 1:
            logger.debug(
                '{}- {}: {}'.format(SPACE, controller, occurences))
            fail = True
    if fail:
        return False

    return True


def get_controllers_groups(controllers, get_direction=False):
    logger = logging.getLogger('get_controllers_groups')
    logger.setLevel(logging.INFO)

    controllers_groups = []
    if not controllers:
        return controllers_groups

    logger.debug('{} controllers provided'.format(len(controllers)))

    sorted_controllers = sort_by_tokens_amount(controllers)
    logger.debug('')
    logger.debug('sorted_controllers:')
    used_controllers = []
    for controller in sorted_controllers:
        logger.debug('{}- controller: {}'.format(SPACE, controller))

        logger.debug(
            '{}- used_controllers: {}'.format(SPACE, used_controllers))
        best_group_members = []
        group_members, used_controllers = get_best_group_from_name(
            controller, sorted_controllers, used_controllers,
            allow_full_group=False)
        logger.debug(
            '{}Found {} group members: {}'
            .format(SPACE * 2, len(group_members), group_members))
        logger.debug(
            '{}- used_controllers: {}'.format(SPACE, used_controllers))
        best_group_members = list(group_members)
        if len(group_members) == 1:
            group_members, used_controllers = get_best_group_from_name(
                controller, sorted_controllers, used_controllers,
                allow_full_group=True)
        logger.debug(
            '{}found {} group members: {}'
            .format(SPACE * 2, len(group_members), group_members))
        logger.debug(
            '{}- used_controllers: {}'.format(SPACE, used_controllers))
        if len(group_members) > len(best_group_members):
            best_group_members = list(group_members)

        if best_group_members:
            controllers_groups.append(best_group_members)

    if check_controllers_groups(controllers, controllers_groups):
        index_groups = convert_to_index_groups(controllers, controllers_groups)
        return index_groups
    else:
        RuntimeError('Something went wrong')


def get_item_color(item):
    '''
    Returns the color of a maya item in RGB 255 code
    '''
    logger = logging.getLogger('get_item_color')
    logger.setLevel(logging.INFO)

    color = None
    color_index = None
    # First look through the shapes
    item_shapes = shapes.get_shapes(item)
    shape_color_indexes = []
    for item_shape in item_shapes:
        shape_color_index = display.get_index_color(item_shape)
        if shape_color_index is not None:
            if shape_color_index not in shape_color_indexes:
                shape_color_indexes.append(shape_color_index)
    if shape_color_indexes:
        # Keep only first found color
        color_index = shape_color_indexes[0]
    # If no color could be found from the shape, look from the transform
    if color_index is None:
        color_index = display.get_index_color(item)
    if color_index is None:
        logger.debug(
            'Unable to find any color for {}'.format(item))
    else:
        logger.debug('Getting rgb code from index {}'.format(color_index))
        rgb_0_1 = display.get_rgb_code_from_index(color_index)
        color = [c * 255 for c in rgb_0_1]
    return color


def select_controllers(controllers_to_select):
    logger = logging.getLogger('select_controllers')
    logger.setLevel(logging.INFO)

    logger.debug('Selecting controllers {}'.format(controllers_to_select))
    selection.select_items(controllers_to_select)
    selected_items = selection.get_selected_items()
    if selected_items:
        logger.debug(
            '{} controllers are now selected.'.format(len(selected_items)))
    else:
        logger.debug('No controller selected.')
    return selected_items
