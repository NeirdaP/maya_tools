import logging
import maya.cmds
from smks_core.utils.rigging import orient


def reorient_template_joints(template_joints):
    if len(template_joints) > 3:
        raise RuntimeError(
            'Please select at most 3 template_joints (target, aiming and up')
    if len(template_joints) < 2:
        raise RuntimeError(
            'Please select at least 2 template_joints (target, and aiming')

    # Duplicate template_joints
    duplicates = []
    for joint in template_joints:
        duplicate = maya.cmds.duplicate(joint, po=True)[0]
        duplicates.append(duplicate)

    orient.reorient_items(duplicates)

    joint = template_joints[1]
    duplicate = duplicates[1]
    for axis in ('X', 'Y', 'Z'):
        old_value = maya.cmds.getAttr('{}.jointOrient{}'.format(joint, axis))
        logging.info('old_value {}'.format(old_value))
        value = maya.cmds.getAttr('{}.jointOrient{}'.format(duplicate, axis))
        logging.info('value {}'.format(value))
        logging.info('Applying value {} to joint {}'.format(value, joint))
        maya.cmds.setAttr('{}.jointOrient{}'.format(joint, axis), value)

    logging.info('Deleting duplicates {}...'.format(duplicates))
    maya.cmds.delete(duplicates)

    logging.info('Reoriented joint {}'.format(joint))
    return True
