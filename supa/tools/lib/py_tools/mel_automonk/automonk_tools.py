import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import scene


def reorient_template_joints(template_joints):
    logger = logging.getLogger('scene')
    if len(template_joints) > 3:
        logger.warning(
            'Please select at most 3 template_joints (target, aiming and up')
        return False
    if len(template_joints) < 2:
        logger.warning(
            'Please select at least 2 template_joints (target, and aiming')
        return False

    # Duplicate template_joints
    duplicates = []
    for joint in template_joints:
        duplicate = maya.cmds.duplicate(joint, po=True)[0]
        duplicates.append(duplicate)

    scene.reorient_items(duplicates)

    joint = template_joints[1]
    duplicate = duplicates[1]
    for axis in ('X', 'Y', 'Z'):
        old_value = maya.cmds.getAttr('{}.jointOrient{}'.format(joint, axis))
        logger.info('old_value {}'.format(old_value))
        value = maya.cmds.getAttr('{}.jointOrient{}'.format(duplicate, axis))
        logger.info('value {}'.format(value))
        logger.info('Applying value {} to joint {}'.format(value, joint))
        maya.cmds.setAttr('{}.jointOrient{}'.format(joint, axis), value)

    logger.info('Deleting duplicates {}...'.format(duplicates))
    maya.cmds.delete(duplicates)

    logger.info('Reoriented joint {}'.format(joint))
    return True
