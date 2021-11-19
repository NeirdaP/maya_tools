import maya.cmds as cmds
import pymel.core as pm
from smks_core.utils.python import logging_tools


def change_rotate_orders(ctrl, config, tilt, twist):
    """
    :param controller: controller on which rotate order should be changed (string)
    :param config: Controller case chosen by user among a choice of (2/3) (Float)
        0 => everything except shoulders
        1 => shoulders
    :param twist: twist axis (string)
    :param tilt: tilt axis (string)
    :return: changed_rotate_orders
    :rtype: list
    """
    if isinstance(ctrl, basestring):
        ctrl = pm.PyNode(ctrl)
    # check that tilt != twist
    if (tilt == twist):
        print "tilt and twist have to be different axis"
        return

    # Define Swing
    swing = 'xyz'
    swing = swing.replace(twist, '')
    swing = swing.replace(tilt, '')

    LOGGER.debug("swing : " + swing)

    # Get rotate order from config specifyed by user
    LOGGER.debug("config : " + str(config))

    changed_rotate_orders = twist + swing + tilt
    if (config == 0):
        changed_rotate_orders = tilt + swing + twist

    print "rotation order : " + changed_rotate_orders

    # Check rotate output connections
    ctrlRotCon = pm.listConnections(ctrl.rotate)

    if ctrlRotCon is not None:
        ctrlJnt = pm.listConnections(ctrlRotCon[0])
        if ctrlJnt is not None:

            print "ctrl joint : " + ctrlJnt[0]
            print "ctrl joint nodeType : " + pm.nodeType(
                ctrlJnt[0], api=True)

            if (pm.nodeType(ctrlJnt[0], api=True) == 'kJoint'):

                # If constraint to jnt then link their RO
                pm.connectAttr(
                    ctrl.rotateOrder, ctrlJnt[0].rotateOrder)

    # apply rotate order
    pm.xform(ctrl, p=True, roo=changed_rotate_orders)

    return changed_rotate_orders
