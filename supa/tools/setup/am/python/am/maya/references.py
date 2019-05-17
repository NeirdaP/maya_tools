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
    logger = logging.getLogger('get_references')
    logger.setLevel(logging.INFO)

    reference_nodes = maya.cmds.ls(type='reference')
    logger.debug('reference_nodes:')

    loaded_reference_nodes = []
    namespaces = []
    for ref_node in reference_nodes:
        logger.debug('{}- {}'.format(SPACE, ref_node))
        if ref_node == 'sharedReferenceNode':
            logger.debug(
                '{}Is the default node and will be ignored.'.format(SPACE * 2))
            continue
        if maya.cmds.referenceQuery(ref_node, isNodeReferenced=True):
            logger.debug('{}Is Weird and will be ignored.'.format(SPACE * 2))
            continue
        if not maya.cmds.referenceQuery(ref_node, isLoaded=True):
            logger.debug('{}Not loaded.'.format(SPACE * 2))
            continue
        namespace = maya.cmds.referenceQuery(ref_node, namespace=True)
        logger.debug('{}namespace: {}'.format(SPACE * 2, namespace))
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
    logger = logging.getLogger('|')
    logger.setLevel(logging.INFO)

    root_namespace = ':'

    # List all references
    reference_nodes = get_references(mode=1)
    logger.info("reference_nodes: '{}'...".format(reference_nodes))

    if reference_nodes:
        for ref_node in reference_nodes:
            # Get file name for each reference
            logger.info("ref_node: '{}'...".format(ref_node))
            if ref_node != 'sharedReferenceNode':
                filename = maya.cmds.referenceQuery(ref_node, filename=True)
                logger.info("filename: '{}'...".format(filename))

                namespace = maya.cmds.referenceQuery(ref_node, namespace=True)
                logger.info("namespace: '{}'...".format(namespace))

                # import reference filename
                logger.info(
                    "Importing reference from '{}'...".format(filename))
                maya.cmds.file(filename, importReference=True)

                if maya.cmds.namespaceInfo(currentNamespace=True) == namespace:
                    maya.cmds.namespace(setNamespace=root_namespace)

                maya.cmds.namespace(
                    moveNamespace=[namespace, root_namespace], force=True)
                maya.cmds.namespace(
                    deleteNamespaceContent=False, removeNamespace=namespace)
