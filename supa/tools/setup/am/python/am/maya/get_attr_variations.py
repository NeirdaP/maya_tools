import maya.cmds
from supa_python import debug_lib as dg


def get_attr_variations(item=None, attr=None, time_range=None, time_step=1):
    '''
    function that returns the variation on an attribute's value over time_range
    by time_step (which is set to 1 by default)
    '''

    if not time_range:
        raise RuntimeError('Need to specify a time_range.')

    if not time_step:
        raise RuntimeError('Need to specify a time_step.')

    if not item:
        raise RuntimeError('Need to specify an item.')

    if not attr:
        raise RuntimeError('Need to specify an attr.')

    attribute = '{}.{}'.format(item, attr)
    if not maya.cmds.objExists(attribute):
        raise RuntimeError('attribute {} does not exist'.format(attribute))

    debug = 0

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = min_time * 10
    scaled_max_time = max_time * 10

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        dg.dPrint(2, debug, 'scaled_time: {}'.format(scaled_time))
        time = float(scaled_time) / 10
        dg.dPrint(2, debug, 'time: {}'.format(time))
        attr_values.append(maya.cmds.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print(
        "within the time range {} - {}, attribute {} hax a max variation of {}"
        .format(min_time, max_time, attribute, variation_delta))

    return variation_delta