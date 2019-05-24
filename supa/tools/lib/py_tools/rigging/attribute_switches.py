import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import attributes

AXES = ('X', 'Y', 'Z')
COLORS = ('R', 'G', 'B')


def create_switch_attribute(
        master_item, attr_name, inputs, labels=None):
    logger = logging.getLogger(':')

    # check master_item input *************************************************
    master_item_msg = "Given master item '{}' doesn't exist.".format(
        master_item)
    if not maya.cmds.objExists(master_item):
        logger.error(master_item_msg)
        raise RuntimeError(master_item_msg)

    # check choices input ****************************************************
    msg = 'Please specify at least two inputs.'
    if not inputs:
        logger.error(msg)
        raise RuntimeError(msg)
    if len(inputs) < 2:
        logger.error(msg)
        raise RuntimeError(msg)

    # check attr_name input ***************************************************
    if not attr_name:
        attr_name_msg = "Given attr_name '{}' is not valid.".format(attr_name)
        logger.error(attr_name_msg)
        raise RuntimeError(attr_name_msg)
    if maya.cmds.objExists('.'.join((master_item, attr_name))):
        attr_exists_msg = "Given attr_name '{}' already exists.".format(
            attr_name)
        logger.error(attr_exists_msg)
        raise RuntimeError(attr_exists_msg)

    logger.info('labels: {}'.format(labels))

    # Core Script *************************************************************
    # Use label if exists
    if labels:
        if not len(labels) == len(inputs):
            labels_msg = (
                'Please make sure that inputs (currently {}) and labels '
                'amounts (currently {}) are identical.'
                .format(len(inputs), len(labels)))
            logger.error(labels_msg)
            raise RuntimeError(labels_msg)
        name_particles = list(labels)
    else:
        name_particles = list(inputs)

    # Create switch_attr
    en = ':'.join(name_particles)
    switch_attr = attributes.add_attr(
        master_item, 'enum', '_'.join(
            (attr_name, 'switch')), en=en, dv=None)

    # Create output attr
    output_attr = attributes.add_attr(
        master_item, 'double', '_'.join((attr_name, 'output')))

    cnds = []
    index = 0
    for name_particle, input_name in zip(name_particles, inputs):

        print('index: {}'.format(index))
        print('name_particle: {}'.format(name_particle))
        print('input_name: {}'.format(input_name))

        # Define condition node name
        cnd_name = '_'.join(
            (master_item, attr_name, name_particle, 'switch', 'cnd'))

        # Create condition node
        cnd = maya.cmds.createNode('condition', n=cnd_name)

        # Condition settings
        maya.cmds.connectAttr(switch_attr, '.'.join((cnd, 'firstTerm')))
        maya.cmds.setAttr('.'.join((cnd, 'secondTerm')), index)

        # Connect condition nodes together in cascade
        maya.cmds.connectAttr(input_name, '.'.join((cnd, 'colorIfTrueR')))

        if not index:
            # Set the first condition node's colorIfFalse attribute to 0 0 0
            maya.cmds.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)
        else:
            # Connect condition nodes together in cascade
            maya.cmds.connectAttr(
                '.'.join((cnds[-1], 'outColor')),
                '.'.join((cnd, 'colorIfFalse')))

        cnds.append(cnd)
        index += 1

    # Use last condition node's outColor as function output
    maya.cmds.connectAttr('.'.join((cnds[-1], 'outColorR')), output_attr)

    return switch_attr, output_attr


def create_unswitch_attribute(
        master_item, attr_name, input_name, labels=None):
    logger = logging.getLogger(':')
    logger.setLevel(logging.DEBUG)

    # check master_item input_name ********************************************
    master_item_msg = "Given master item '{}' doesn't exist.".format(
        master_item)
    if not maya.cmds.objExists(master_item):
        logger.error(master_item_msg)
        raise RuntimeError(master_item_msg)

    # check choices input_name ************************************************
    msg = 'Please specify an input_name.'
    if not input_name:
        logger.error(msg)
        raise RuntimeError(msg)

    # check attr_name input_name **********************************************
    if not attr_name:
        attr_name_msg = "Given attr_name '{}' is not valid.".format(attr_name)
        logger.error(attr_name_msg)
        raise RuntimeError(attr_name_msg)
    if maya.cmds.objExists('.'.join((master_item, attr_name))):
        attr_exists_msg = "Given attr_name '{}' already exists.".format(
            attr_name)
        logger.error(attr_exists_msg)
        raise RuntimeError(attr_exists_msg)

    logger.info('labels: {}'.format(labels))

    # Core Script *************************************************************
    # Use label if exists
    if not labels:
        labels_msg = (
            'Please provide labels for each desired output attribute.'
            .format(len(labels)))
        logger.error(labels_msg)
        raise RuntimeError(labels_msg)

    # Create switch_attr
    en = ':'.join(labels)
    switch_attr = attributes.add_attr(
        master_item, 'enum', '_'.join((attr_name, 'unswitch')), en=en, dv=None)

    cnds = []
    index = 0
    print('COLORS: {}'.format(COLORS))
    print('labels: {}'.format(labels))

    for label, color in zip(labels, COLORS):

        print('index: {}'.format(index))
        print('label: {}'.format(label))

        # Define condition node name
        cnd_name = '_'.join(
            (master_item, attr_name, label, 'switch', 'cnd'))

        # Create condition node
        cnd = maya.cmds.createNode('condition', n=cnd_name)
        print('cnd: {}'.format(cnd))

        # Condition settings
        maya.cmds.connectAttr(switch_attr, '.'.join((cnd, 'firstTerm')))
        maya.cmds.setAttr('.'.join((cnd, 'secondTerm')), index)

        # Connect condition nodes together in cascade
        maya.cmds.connectAttr(
            input_name, '{}.colorIfTrue{}'.format(cnd, color))

        if not index:
            # Set the first condition node's colorIfFalse attribute to 0 0 0
            maya.cmds.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)
        else:
            # Connect condition nodes together in cascade
            maya.cmds.connectAttr(
                '.'.join((cnds[-1], 'outColor')),
                '.'.join((cnd, 'colorIfFalse')))

        cnds.append(cnd)
        index += 1

    # Create output attr
    output_attrs = attributes.add_attr(
        master_item, 'double3', '_'.join((attr_name, 'output')), children=AXES)
    sub_attrs = list(output_attrs[1:])
    for attr, color in zip(sub_attrs, COLORS):
        maya.cmds.connectAttr(
            '.'.join((cnds[-1], 'outColor{}'.format(color))), attr)

    return switch_attr, output_attrs
