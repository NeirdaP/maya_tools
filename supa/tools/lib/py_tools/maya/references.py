import maya.cmds
import logging


SPACE = ' ' * 4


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
    '''
    Returns every reference nodes from current scene
    '''
    # logger = logging.getLogger('get_references')
    # logger.setLevel(logging.INFO)

    reference_nodes = maya.cmds.ls(type='reference')
    logging.debug('reference_nodes:')

    loaded_reference_nodes = []
    namespaces = []
    for ref_node in reference_nodes:
        logging.debug('{}- {}'.format(SPACE, ref_node))
        if ref_node == 'sharedReferenceNode':
            logging.debug(
                '{}Is the default node and will be ignored.'.format(SPACE * 2))
            continue
        if maya.cmds.referenceQuery(ref_node, isNodeReferenced=True):
            logging.debug('{}Is Weird and will be ignored.'.format(SPACE * 2))
            continue
        if not maya.cmds.referenceQuery(ref_node, isLoaded=True):
            logging.debug('{}Not loaded.'.format(SPACE * 2))
            continue
        namespace = maya.cmds.referenceQuery(ref_node, namespace=True)
        logging.debug('{}namespace: {}'.format(SPACE * 2, namespace))
        loaded_reference_nodes.append(ref_node)
        namespaces.append(namespace)

    if mode == 0:
        return namespaces
    elif mode == 1:
        return loaded_reference_nodes
    elif mode == 2:
        return reference_nodes


def get_references_namespace():
    namespaces = []
    for reference in get_references():
        namespace = maya.cmds.referenceQuery(reference, parentNamespace=True)
    namespaces.append(namespace)
    return namespaces


def import_references(delete_namespace=True):
    '''
    Import every file from reference in the scene
    '''
    # logger = logging.getLogger('|')
    # logger.setLevel(logging.INFO)

    root_namespace = ':'

    # List all references
    logging.info("Getting reference_nodes...")
    reference_nodes = get_references(mode=1)
    logging.info(
        "{}Found {} reference_nodes.".format(SPACE, len(reference_nodes)))

    if not reference_nodes:
        logging.info('No reference_node to import.')
        return True

    logging.info("Importing reference_nodes...")
    for ref_node in reference_nodes:
        # Get file name for each reference
        logging.info("{}- {}...".format(SPACE, ref_node))
        if ref_node != 'sharedReferenceNode':
            filename = maya.cmds.referenceQuery(ref_node, filename=True)
            logging.info("{}filename: '{}'...".format(SPACE * 2, filename))

            reference_namespace = maya.cmds.referenceQuery(ref_node, namespace=True)
            logging.info(
                "{}reference_namespace: '{}'...".format(SPACE * 2, reference_namespace))

            # import reference filename
            logging.info(
                "{}Importing reference from '{}'...".format(
                    SPACE * 3, filename))
            maya.cmds.file(filename, importReference=True)

            logging.info(
                "{}Checking current namespace...".format(SPACE * 3))
            current_namespace = maya.cmds.namespaceInfo(
                currentNamespace=True)
            logging.info("{}current_namespace: '{}'".format(
                SPACE * 4, current_namespace))

            if current_namespace == reference_namespace:
                logging.info(
                    "{}current_namespace is reference_namespace :'{}'."
                    .format(SPACE * 5, reference_namespace))
                logging.info(
                    "{}Setting current_namespace to root ':' instead..."
                    .format(SPACE * 6))
                maya.cmds.namespace(setNamespace=root_namespace)
                logging.info(
                    "{}current_namespace: '{}'"
                    .format(
                        SPACE * 7, maya.cmds.namespaceInfo(
                            currentNamespace=True)))

            logging.info(
                "{}Moving reference_namespace ({})'s content to "
                "root_namespace...".format(SPACE * 5, reference_namespace))
            maya.cmds.namespace(
                moveNamespace=[reference_namespace, root_namespace],
                force=True)

            logging.info(
                "{}Deleting (now empty) reference_namespace '{}' with all"
                " of its content...".format(
                    SPACE * 5, reference_namespace))
            maya.cmds.namespace(
                deleteNamespaceContent=True,
                removeNamespace=reference_namespace)

    logging.info('Successfully imported {} reference nodes'.format(
        len(reference_nodes)))
    return True
