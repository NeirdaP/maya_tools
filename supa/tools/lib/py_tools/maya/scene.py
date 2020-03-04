"""Scene Module."""
import sys
import traceback
import maya.cmds
import maya.mel
import logging


SPACE = ' ' * 4


# Display ---------------------------------------------------------------------
def mPrint(message):
    sys.stdout.write(message + '\n')


# Scene name / path -----------------------------------------------------------
def get_scene_full_path():
    return maya.cmds.file(q=True, sn=True)


def delete_unused_nodes():
    logging.info('Looking for unused nodes in the scene...')
    maya.mel.eval('MLdeleteUnused;')
    return 0


# Plug-ins --------------------------------------------------------------------
def wipe_plugins():
    logging.info('Looking for unknown plugins in the scene...')
    unknownPlugins = maya.cmds.unknownPlugin(q=True, list=True)
    if unknownPlugins:
        logging.info(
            '{}Found {} unknown plugins:'.format(SPACE, len(unknownPlugins)))
        for plugin in unknownPlugins:
            logging.debug('{}- {}'.format(SPACE * 2, plugin))

        logging.debug('')
        logging.debug("{}Removing plugins...".format(SPACE * 2))
        for plugin in unknownPlugins:
            logging.debug("{}Removing '{}'...".format(SPACE * 3, plugin))
            try:
                maya.cmds.unknownPlugin(plugin, remove=True)
            except Exception:
                traceback.print_exc()
        logging.info('Scene was cleaned from Unknown plugins.')

    else:
        logging.info('No Unknown plugins found in the scene.')


# Selection -------------------------------------------------------------------
def get_selection(long_name=True):
    selected_items = maya.cmds.ls(selection=True, long=long_name)
    return selected_items


def reorient_items(items):
    logger = logging.getLogger('scene')
    if not items:
        logger.warning(
            'Please select at least 2 items to reorient (target, and aiming).')
        return False

    # Reorient
    items_amount = len(items)
    if items_amount < 2 or items_amount > 3:
        logger.warning(
            'Wrong amount of items {}'.format(items_amount))
        return False

    target_item = items[0]
    item_to_reorient = items[1]

    # Set default aim and up settings
    settings = {
        'aimVector': [1.0, 0.0, 0.0],
        'upVector': [0.0, 1.0, 0.0]
    }

    # If 3 items were provided for the reorient, the third item is considered
    # as an up object and settings dict is updated accordingly
    if items_amount == 3:
        up_item = items[2]
        settings['worldUpType'] = 'object'
        settings['worldUpObject'] = up_item

    logger.debug(
        "maya.cmds.aimConstraint('{}', '{}', **{})"
        .format(target_item, item_to_reorient, str(settings)))

    # Create constraint
    aim_constraint = maya.cmds.aimConstraint(
        target_item, item_to_reorient, **settings)
    logger.info('aim_constraint: {}'.format(aim_constraint))
    maya.cmds.delete(aim_constraint)

    logger.info(
        'Looking for item_to_reorient ({}) type...'.format(item_to_reorient))
    item_type = maya.cmds.objectType(item_to_reorient)
    logger.info(
        'item_type ({}).'.format(item_type))
    if item_type == 'joint':
        logger.info(
            "Freezing joint ({})'s rotates...".format(item_to_reorient))
        maya.cmds.makeIdentity(item_to_reorient, apply=True)
    return item_to_reorient


def get_namespaces():
    return maya.cmds.namespaceInfo(listOnlyNamespaces=True, r=False)


def check_namespace(namespace):
    return maya.cmds.namespace(exists=namespace)


def delete_namespace(namespace):
    """Delete given namespace (and its content) from the scene."""
    if maya.cmds.namespaceInfo(currentNamespace=True) == namespace:
        maya.cmds.namespace(setNamespace=':')

    maya.cmds.namespace(
        deleteNamespaceContent=True, removeNamespace=namespace)


def offset_time_range(offset_value):
    maya.cmds.undoInfo(openChunk=True)
    try:
        for param in (
                'minTime',
                'maxTime',
                'animationStartTime',
                'animationEndTime'):
            value = maya.cmds.playbackOptions(**{'query': True, param: True})
            maya.cmds.playbackOptions(**{param: value + offset_value})
    except Exception:
        traceback.print_exc()
    maya.cmds.undoInfo(closeChunk=True)


def get_empty_layers():
    layers = maya.cmds.ls(typ='displayLayer')
    empty_layers = []
    if layers:
        logging.info('scene has {} display layers:'.format(len(layers)))
        for layer in layers:
            logging.info('{}- {}'.format(SPACE, layer))
            members = maya.cmds.editDisplayLayerMembers(layer, query=True)
            if members:
                logging.info('{}{} members'.format(SPACE * 2, len(members)))
            else:
                logging.info('{} no member'.format(SPACE * 2))
                empty_layers.append(layer)
    return empty_layers


def delete_empty_layers():
    empty_layers = get_empty_layers()
    for layer in empty_layers:
        logging.info('deleting layer: {}...'.format(layer))
        try:
            maya.cmds.delete(layer)
        except Exception as e:
            print 'Exception: {}'.format(e)


def open_chunk():
    """
    Open an undo chunk.

    This allows user to undo all the rigging in a single Undo command
    """
    logging.debug(
        '\n{0}\nOpening rig_eye Undo Chunk\n{0}'.format('-' * 80))
    maya.cmds.undoInfo(openChunk=True)


def close_chunk():
    """
    Close an undo chunk.

    This allows user to undo all the rigging in a single Undo command
    """
    logging.debug(
        '\n{0}\nClosing rig_eye Undo Chunk\n{0}'.format('-' * 80))
    maya.cmds.undoInfo(closeChunk=True)


def lock_node(item, state):
    logging.info("setting lock state '{}' to item: {}".format(state, item))
    if not maya.cmds.objExists(item):
        raise RuntimeError('item {} does not exist.'.format(item))
    maya.cmds.lockNode(item, lock=state)


def lock_nodes(items, state):
    for item in items:
        lock_node(item, state)
