import traceback
from smks_core.utils.python import logging_tools
try:

    from smks_core.rigging import attribute_switches
    from smks_core.pipe import path_tools
    import maya.cmds
    # reload(attribute_switches)
    inputs = []
    prefix = 'mod:Hair'
    suffixes = ('msh', 'geo')
    attribute_name = 'visibility'
    asset = path_tools.get_scene_info('asset')
    LOGGER.info('asset: {}'.format(asset))

    for suffix in suffixes:
        hair_pattern = '{}{}_{}.{}'.format(
            prefix, asset, suffix, attribute_name)
        items = maya.cmds.ls(hair_pattern)
        if not items:
            raise RuntimeError(
                'Unable to find Hair nammed {}'.format(hair_pattern))
        if len(items) > 1:
            raise RuntimeError(
                'More than one object matches pattern: {}'.format(
                    hair_pattern))
        inputs.append(items[0])

    labels = ['Anim', 'Render']

    attribute_switches.create_switch_attribute(
        master_item='VALID_ActorBase_setup:spine_05_ctrl',
        attr_name='hair_switch',
        inputs=inputs,
        labels=labels)
except Exception:
    traceback.print_exc()
