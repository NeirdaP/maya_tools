import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import attributes, blendshapes, deformers
from supa.tools.lib.py_tools.rigging import add_grouped_blendshapes

reload(attributes)
reload(blendshapes)
reload(deformers)
reload(add_grouped_blendshapes)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)

reload(deformers)
reload(blendshapes)

SPACE = ' ' * 4


def get_input_blendshapes_from_item(item=''):
    '''
    Returns a list of input blendshapes of a given item
    '''
    logger = logging.GetLogger('|')

    related_blendshape_nodes = deformers.get_related_deformer(
        item=item, deformer_type='blendshape')
    if not related_blendshape_nodes:
        logger.debug(
            "{}Error: item '{}' is not connected to a blendshape node"
            .format(SPACE * 2, item))

    input_targets = []
    for related_blendshape_node in related_blendshape_nodes:
        blendshape_node_inputTarget_attribute = (
            '{}.inputTarget'.format(related_blendshape_node))
        input_targets.extend(maya.cmds.listConnections(
            blendshape_node_inputTarget_attribute))

    return input_targets


def copy_blendshape_node(blendshape_nodes=[], destination_item=''):
    logger = logging.getLogger('|')
    if maya.cmds.objExists(source_item) == 0:
        print(
            "Error: Given source_item '{}' doesn't exist.".format(source_item))
        return False

    if maya.cmds.objExists(destination_item) == 0:
        print(
            "Error: Given destination_item '{}' doesn't exist."
            .format(destination_item))
        return False

    # get source blendshape node (rename it if necessary)
    # blendshape_nodes = deformers.get_related_deformer(
    #     item=source_item, deformer_type='blendshape')

    new_blendshape_nodes = []
    for blendshape_node in blendshape_nodes:
        # get source input blendshapes (check if they are all in the scene)
        input_blendshapes = blendshapes.get_input_blendshapes_from_node(
            blendshape_node=blendshape_node)

        new_bsNode_name = '{}_bsNode' % destination_item
        if maya.cmds.objExists(new_bsNode_name):
            logger.debug(
                '{}A blendshape node named "{}" already exists in the scene. '
                'Renaming it...'.format(SPACE * 3, new_bsNode_name))
            maya.cmds.rename(new_bsNode_name, '{}_old' % new_bsNode_name)
            if maya.cmds.objExists(new_bsNode_name):
                logger.debug(
                    '{}Error: A blendshape node named "{}" still exists in the'
                    ' scene even after renaming it!'
                    .format(SPACE * 4, new_bsNode_name))
                return

        # create a new blendshape node on destination_item with
        # all the source input blendshapes
        new_blendshape_node = maya.cmds.blendShape(
            input_blendshapes, destination_item, tc=False, n=new_bsNode_name)
        new_blendshape_nodes.append(new_blendshape_node)

    return new_blendshape_nodes


def add_grouped_attrs(base_item, attrs_hierarchy_dict, search_replace={}):
    attrs = []
    separators = []
    for attr_name, children_dict in attrs_hierarchy_dict.iteritems():
        if children_dict:
            nice_name = str(attr_name)
            for search, replace in search_replace.iteritems():
                nice_name = attr_name.replace(search, replace)
            separators.append(
                attributes.add_attr(
                    base_item, 'separator', attr_name, nn=nice_name))
            add_grouped_attrs(
                base_item, children_dict, search_replace=search_replace)
        else:
            attrs.append(
                attributes.add_attr(
                    base_item, 'double', attr_name,
                    min_value=0, max_value=10))
    return attrs


def remote_blendshapes(
        bs_node='', bs_grp='', base_item='', remote_item=None,
        remote_factor=1.0):

    if (not bs_node and not bs_grp) or (bs_node and bs_grp):
        LOGGER.error('Please provide either a blendShape node or a bs group')
        return False
    elif bs_grp and not bs_node:
        bs = add_grouped_blendshapes.get_shaped_children(bs_grp)
        hierarchy_dict = add_grouped_blendshapes.get_hierarchy_dict(bs_grp)
        bs_node = maya.cmds.blendShape(
            bs, base_item, name='{}_bs_node'.format(base_item))[0]
    elif bs_node and not bs_grp:
        bs_node_exists = maya.cmds.objExists(bs_node)
        bs_node_type = maya.cmds.objectType(bs_node)
        if not bs_node_exists or bs_node_type != 'blendShape':
            LOGGER.error('Please provide a blendShape node')
            return False
    else:
        LOGGER.error('Unexpected event.')
        return False

    LOGGER.info('bs_node {}...'.format(bs_node))

    if not remote_item:
        remote_item = maya.cmds.createNode('transform', name='{}_remote_null')

    # Get bs_names --------------------------------------------------------
    LOGGER.info('Getting bs_names from bs_node {}...'.format(bs_node))
    bs_names = blendshapes.get_blendshapes_name_from_node(bs_node)
    if not bs_names:
        LOGGER.error('No blendShapes could be found from given node.')
        return False

    add_grouped_attrs(
        remote_item, hierarchy_dict, search_replace={'_bs_grp': ''})

    for bs_name in bs_names:
        # Add attr to remotely control the blendshape
        remote_attr = '{}.{}'.format(remote_item, bs_name)
        bs_attr = '{}.{}'.format(bs_node, bs_name)
        LOGGER.info('bs_attr: {}'.format(bs_attr))

        if remote_factor != 1.0:
            # Create mult double linear
            mult = maya.cmds.createNode(
                'multDoubleLinear', name='{}_mult'.format(bs_name))
            maya.cmds.connectAttr(remote_attr, '{}.input1'.format(mult))
            maya.cmds.setAttr('{}.input2'.format(mult), remote_factor)
            maya.cmds.connectAttr('{}.output'.format(mult), bs_attr)
        else:
            maya.cmds.connectAttr(remote_attr, bs_attr)

    maya.cmds.select(remote_item, replace=True)
