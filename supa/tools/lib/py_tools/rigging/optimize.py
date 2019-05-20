import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import skin
from supa.tools.lib.py_tools.qt import dialogs

reload(skin)
reload(dialogs)

SPACE = ' ' * 4


def skin_to_constraint(items):
    logger = logging.getLogger('skin_to_constraint')
    logger.setLevel(logging.DEBUG)

    single_influenced_items = skin.get_single_influenced_items(items)
    if not single_influenced_items:
        message = "No single_influenced_item to optimize."
        logger.error(message)
        raise IndexError(message)

    logger.debug(
        "Found '{}' single_influenced_items".format(
            len(single_influenced_items)))

    message = (
        "You are about to remove {} single influence skinCluster nodes and "
        "replace them by parent and scale constraints.\nDo you want to "
        "continue?".format(len(single_influenced_items)))
    my_instance = dialogs.ConfirmDialog(message)
    if not my_instance.exec_():
        message = "Optimization Aborted by user."
        logger.error(message)
        raise IndexError(message)

    for item, influence in single_influenced_items:
        # Get related SkinClusters names
        skinClusters = skin.get_relatedSkinClusters(item)
        logger.debug("{}skinClusters: {}".format(SPACE, skinClusters))
        if skinClusters:
            logger.debug(
                "{}Found {} skinClusters on item '{}'".format(
                    SPACE, len(skinClusters), item))
            for skinCluster in skinClusters:
                # Delete skinClusters
                logger.debug(
                    "{}Deleting '{}'...".format(SPACE * 2, skinCluster))
                maya.cmds.delete(skinCluster)

                # Replacing each skinCluster by two constraints
                for channel in ('t', 'r', 's', 'v'):
                    if channel == 'v':
                        maya.cmds.setAttr(
                            '{}.{}'.format(item, channel), lock=False)
                    else:
                        for axis in ('x', 'y', 'z'):
                            maya.cmds.setAttr(
                                '{}.{}{}'.format(item, channel, axis),
                                lock=False)

                maya.cmds.parentConstraint(influence, item, mo=True)
                maya.cmds.scaleConstraint(influence, item, mo=True)

    logger.info(
        "Successfully optimized '{}' skinClusters.".format(
            len(single_influenced_items)))
