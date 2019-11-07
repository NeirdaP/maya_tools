"""References Module."""
import maya.cmds
import logging
import maya.utils
from . import lib

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
handler = maya.utils.MayaGuiLogHandler()
formatter = logging.Formatter("%(asctime)s %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

SPACE = ' ' * 4


def get_ref_nodes(ignore_shared_ref_node=True):
    """Return every ref node from the current scene."""
    ref_nodes = maya.cmds.ls(type='reference')
    if ignore_shared_ref_node:
        logger.info('{} is the default ref node and will be ignored.'.format(
            lib.SHARED_REF_NODE))
        if lib.SHARED_REF_NODE in ref_nodes:
            ref_nodes.remove(lib.SHARED_REF_NODE)
    return ref_nodes


def get_refEdits(file_path=''):
    edit_nodes = maya.cmds.referenceQuery(file_path, en=True)
    print "\n\nEdit Nodes: %d" % len(edit_nodes)
    for edit_node in edit_nodes:
        print edit_node

    edit_attrs = maya.cmds.referenceQuery(file_path, ea=True)
    print "\nEdit Attrs: %d" % len(edit_attrs)
    for edit_attr in edit_attrs:
        print edit_attr

    edit_commands = maya.cmds.referenceQuery(
        file_path, ec='disconnectAttr', en=True)
    print "\nEdit Commands: %d" % len(edit_commands)
    for edit_command in edit_commands:
        print edit_command

    load_state = maya.cmds.referenceQuery(file_path, il=True)
    print "\nLoad State of the Reference: %d" % load_state

    for edit_command in edit_commands:
        maya.cmds.referenceEdit(
            file_path, editCommand='disconnectAttr', removeEdits=True)


def remove_reference_editCommands(file_path='', editCommand=''):
    logger = logging.getLogger('|')
    logger.info("Make sure that reference is unloaded")
    load_state = maya.cmds.referenceQuery(file_path, il=True)
    print "\nLoad State of the Reference: %d" % load_state

    maya.cmds.referenceEdit(
        file_path, editCommand=editCommand, removeEdits=True, fld=True,
        scs=True)


def get_references(mode=0):
    """Return every reference nodes from current scene."""
    ref_nodes = get_ref_nodes()
    logger.debug('ref_nodes:')

    loaded_ref_nodes = []
    namespaces = []
    for ref_node in ref_nodes:
        logger.debug('{}- {}'.format(SPACE, ref_node))
        if ref_node == lib.SHARED_REF_NODE:

            continue
        if maya.cmds.referenceQuery(ref_node, isNodeReferenced=True):
            logger.debug('{}Is Weird and will be ignored.'.format(SPACE * 2))
            continue
        if ref_node == '_UNKNOWN_REF_NODE_':
            logger.debug('{}Is Weird and will be ignored.'.format(SPACE * 2))
            continue

        load_state = False
        try:
            load_state = maya.cmds.referenceQuery(ref_node, isLoaded=True)
        except Exception:
            logger.debug('{}Is Weird and will be ignored.'.format(SPACE * 2))
            continue

        if not load_state:
            logger.debug('{}Not loaded.'.format(SPACE * 2))
            continue
        namespace = maya.cmds.referenceQuery(ref_node, namespace=True)
        logger.debug('{}namespace: {}'.format(SPACE * 2, namespace))
        loaded_ref_nodes.append(ref_node)
        namespaces.append(namespace)

    if mode == 0:
        return namespaces
    elif mode == 1:
        return loaded_ref_nodes
    elif mode == 2:
        return ref_nodes


def get_ref_namespace(ref_node, short_name=True):
    """Return the namespace for any given reference Node."""
    ref_ns = maya.cmds.referenceQuery(
        ref_node, namespace=True, shortName=short_name)
    logging.info("Ref node '{}' namespace is: '{}'".format(ref_node, ref_ns))
    return ref_ns


def get_ref_file_path(ref_node):
    """Return the file_path for any given reference Node."""
    file_path = maya.cmds.referenceQuery(ref_node, filename=True)
    logging.info("Ref node '{}' file_path is: '{}'".format(ref_node, file_path))
    return file_path


def get_references_namespace():
    namespaces = []
    references = get_references()
    logging.info('references:')
    if references:
        for reference in references:
            logging.info('{}- {}'.format(SPACE, reference))
            namespace = maya.cmds.referenceQuery(reference, parentNamespace=True)
            namespaces.append(namespace)
    return namespaces


def import_references(delete_namespace=True):
    """Import every file from reference in the scene."""
    # List all references
    logger.info("Getting ref_nodes...")
    ref_nodes = get_ref_nodes()
    logger.info(
        "{}Found {} ref_nodes.".format(SPACE, len(ref_nodes)))

    if not ref_nodes:
        logger.info('No reference_node to import.')
        return True

    logger.info("Importing ref_nodes...")
    for ref_node in ref_nodes:
        # Get file name for each reference
        logger.info("{}- {}...".format(SPACE, ref_node))
        if ref_node != 'sharedReferenceNode':
            filename = maya.cmds.referenceQuery(ref_node, filename=True)
            logger.info("{}filename: '{}'...".format(SPACE * 2, filename))

            reference_namespace = maya.cmds.referenceQuery(ref_node, namespace=True)
            logger.info(
                "{}reference_namespace: '{}'...".format(SPACE * 2, reference_namespace))

            # import reference filename
            logger.info(
                "{}Importing reference from '{}'...".format(
                    SPACE * 3, filename))
            maya.cmds.file(filename, importReference=True)

            logger.info(
                "{}Checking current namespace...".format(SPACE * 3))
            current_namespace = maya.cmds.namespaceInfo(
                currentNamespace=True)
            logger.info("{}current_namespace: '{}'".format(
                SPACE * 4, current_namespace))

            if current_namespace == reference_namespace:
                logger.info(
                    "{}current_namespace is reference_namespace :'{}'."
                    .format(SPACE * 5, reference_namespace))
                logger.info(
                    "{}Setting current_namespace to root namespace '{}' "
                    "instead...".format(SPACE * 6, lib.ROOT_NS))
                maya.cmds.namespace(setNamespace=lib.ROOT_NS)
                logger.info(
                    "{}current_namespace: '{}'"
                    .format(
                        SPACE * 7, maya.cmds.namespaceInfo(
                            currentNamespace=True)))

            logger.info(
                "{}Moving reference_namespace ({})'s content to "
                "lib.ROOT_NS...".format(SPACE * 5, reference_namespace))
            maya.cmds.namespace(
                moveNamespace=[reference_namespace, lib.ROOT_NS],
                force=True)

            logger.info(
                "{}Deleting (now empty) reference_namespace '{}' with all"
                " of its content...".format(
                    SPACE * 5, reference_namespace))
            maya.cmds.namespace(
                deleteNamespaceContent=True,
                removeNamespace=reference_namespace)

    logger.info('Successfully imported {} reference nodes'.format(
        len(ref_nodes)))
    return True


def get_ref_root_nodes(ref_node):
    """Return transform type root nodes of a given reference."""
    content_nodes = maya.cmds.referenceQuery(ref_node, nodes=True)
    transforms = maya.cmds.ls(content_nodes[0], l=True, type='transform')
    for transform in transforms:
        logging.debug(transform)
    return transforms


def edit_ref(ref_node, file_path='', namespace='', node_name=''):
    """Edit any given refenrece's properties."""
    if not maya.cmds.objExists(ref_node):
        raise RuntimeError("ref_node '{}' does not exist".format(ref_node))

    if file_path:
        logging.info('Changing ref file_path for: {}'.format(file_path))
        logging.info('{}Reloading reference...'.format(SPACE))
        maya.cmds.file(file_path, loadReference=ref_node)

    if namespace:
        current_namespace = get_ref_namespace(ref_node)
        logging.info(
            "Changing ref namespace ('{}') for: {}".format(
                current_namespace, namespace))
        maya.cmds.namespace(rename=[current_namespace, namespace])

    if node_name:
        logging.info('Changing ref node_name for: {}'.format(node_name))
        # Unlocking Ref Node
        logging.info('{}Unlocking Ref Node...'.format(SPACE))
        maya.cmds.lockNode(ref_node, lock=False)

        # Rename Ref Node
        logging.info('Renaming Ref Node {} into {}...'.format(
            SPACE, ref_node, node_name))
        new_ref_node = maya.cmds.rename(ref_node, node_name)
        logging.info(
            '{}new_ref_node: {}'.format(SPACE * 2, new_ref_node))

        # Relocking Ref Node
        maya.cmds.lockNode(new_ref_node, lock=True)
        return new_ref_node
    return ref_node

def replace_reference(search, replace):
    """Replace a reference by another existing reference."""
    logging.info('Getting reference nodes...')
    ref_nodes = get_ref_nodes()

    for ref_node in ref_nodes:
        logging.info('{}- {}'.format(SPACE, ref_node))
        if search in ref_node:
            new_name = ref_node.replace(search, replace)
            print new_name

            # Change ForAnim Path
            logging.info('{}Changing ForAnim Path...'.format(SPACE))
            current_path = maya.cmds.referenceQuery(
                ref_node, filename=True)
            logging.info(
                '{}current_path: {}'.format(SPACE * 2, current_path))
            new_path = current_path.replace(search, replace)
            logging.info('{}new_path: {}'.format(SPACE * 2, new_path))
            # file_name = maya.cmds.getAttr(
            #     '{}.fileNames[0]'.format(ref_node))
            # logging.info('{}file_name: {}'.format(SPACE * 2, file_name))
            logging.info('{}Reloading reference from new_path...'.format(SPACE))
            maya.cmds.file(new_path, loadReference=ref_node)

            # Rename Namespace
            logging.info('{}Renaming Namespace...'.format(SPACE))
            current_namespace = maya.cmds.referenceQuery(
                ref_node, namespace=True).split(':')[-1]
            logging.info('{}current_namespace: {}'.format(
                SPACE * 2, current_namespace))
            new_namespace = current_namespace.replace(search, replace)
            logging.info(
                '{}new_namespace: {}'.format(SPACE * 2, new_namespace))
            maya.cmds.namespace(
                rename=[current_namespace, new_namespace])

            # Unlocking Ref Node
            logging.info('{}Unlocking Ref Node...'.format(SPACE))
            maya.cmds.lockNode(ref_node, lock=False)

            # Rename Ref Node
            logging.info('Renaming Ref Node {} into {}...'.format(
                SPACE, ref_node, new_name))
            new_ref_node = maya.cmds.rename(ref_node, new_name)
            logging.info(
                '{}new_ref_node: {}'.format(SPACE * 2, new_ref_node))

            # Relocking Ref Node
            maya.cmds.lockNode(new_ref_node, lock=True)


def rename_ref_node(ref_node):
    # Rename Namespace
    logging.info('{}Getting Namespace from Ref Node...'.format(SPACE))
    current_namespace = maya.cmds.referenceQuery(
        ref_node, namespace=True).split(':')[-1]
    logging.info('{}current_namespace: {}'.format(
        SPACE * 2, current_namespace))
    # new_namespace = current_namespace.replace(search, replace)
    # logging.info(
    #     '{}new_namespace: {}'.format(SPACE * 2, new_namespace))
    # maya.cmds.namespace(
    #     rename=[current_namespace, new_namespace])

    # Unlocking Ref Node
    logging.info('{}Unlocking Ref Node...'.format(SPACE))
    maya.cmds.lockNode(ref_node, lock=False)

    # Rename Ref Node
    new_name = '{}RN'.format(current_namespace)

    logging.info('Renaming Ref Node {} into {}...'.format(
        SPACE, ref_node, new_name))
    new_ref_node = maya.cmds.rename(ref_node, new_name)
    logging.info(
        '{}new_ref_node: {}'.format(SPACE * 2, new_ref_node))

    # Relocking Ref Node
    maya.cmds.lockNode(new_ref_node, lock=True)