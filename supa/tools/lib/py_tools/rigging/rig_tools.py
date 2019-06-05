import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import attributes, name, shapes, display
from supa.tools.lib.py_tools.maya import create_items
from . import lib, shapes_lib_manager, curve_tools
reload(attributes)
reload(name)
reload(shapes)
reload(display)
reload(create_items)
reload(shapes_lib_manager)
reload(curve_tools)

SPACE = ' ' * 4


def create_controller(
        shape_type,
        name='new_controller',
        suffix='anim',
        direction=(0, 1, 0),
        scale=(1, 1, 1)):
    logger = logging.getLogger('create_controller')
    logger.setLevel(logging.INFO)

    shapes_dicts = shapes_lib_manager.get_shape_dicts(shape_type)

    curve_item = curve_tools.build_curve(
        {shape_type: shapes_dicts}, direction=direction, scale=scale,
        name=name, suffix=suffix)

    logger.debug('curve_item: {}'.format(curve_item))
    return curve_item


def add_null(item, suffix='null'):
    '''
    Add a null as a parent of the given item
    '''
    logger = logging.getLogger('add_null')
    logger.setLevel(logging.DEBUG)

    logger.debug('item: {}'.format(item))

    # Get parent_name ---------------------------------------------------------
    parent_name = ''
    parents = maya.cmds.listRelatives(item, parent=True)
    if parents:
        parent_name = parents[0]
    logger.debug('parent_name: {}'.format(parent_name))
    # -------------------------------------------------------------------------

    # Get null_name -----------------------------------------------------------
    null_name = name.resolve_name('_'.join((item, suffix)))
    logger.debug('null_name: {}'.format(null_name))
    # -------------------------------------------------------------------------

    # Create null -------------------------------------------------------------
    new_null = maya.cmds.createNode('transform', n=null_name)
    logger.debug('new_null: {}'.format(new_null))

    matrix = maya.cmds.xform(item, q=True, ws=True, matrix=True)
    maya.cmds.xform(new_null, ws=True, matrix=matrix)

    if parent_name:
        new_null = maya.cmds.parent(new_null, parent_name, absolute=True)[0]
        logger.debug('new_null (after rename): {}'.format(new_null))

    item_renamed = maya.cmds.parent(item, new_null)[0]
    logger.debug('item_renamed: {}'.format(item_renamed))

    if maya.cmds.objectType(item_renamed) == 'joint':
        for channel in ('r', 'jo'):
            for axis in 'xyz':
                maya.cmds.setAttr(
                    '{}.{}{}'.format(item_renamed, channel, axis), 0)

    logger.debug('new_null: {}'.format(new_null))
    # -------------------------------------------------------------------------

    return new_null, item_renamed


def add_nulls(items):
    '''
    Add nulls as parent of each given items
    '''
    maya.cmds.undoInfo(openChunk=True)
    nulls = []
    renamed_items = []
    for item in items:
        null, renamed_item = add_null(item)
        nulls.append(null)
        renamed_items.append(renamed_item)
    maya.cmds.undoInfo(closeChunk=True)
    return nulls, renamed_items


def add_cancel_null(item, cancel_attrs=('t',)):
    '''
    Add a cancel null as parent of the given item
    '''
    maya.cmds.undoInfo(openChunk=True)

    logger = logging.getLogger('add_cancel_null')
    logger.setLevel(logging.INFO)

    # root_null = add_null(item, 'root_null')
    root_null, item = add_null(item, 'root_null')
    logger.debug('root_null: {}'.format(root_null))

    # cancel_null = add_null(item, 'cancel_null')
    cancel_null, item = add_null(item, 'cancel_null')
    logger.debug('cancel_null: {}'.format(cancel_null))

    for attr in cancel_attrs:
        logger.debug('{}connecting attr {}...'.format(SPACE, attr))
        item_attr = '.'.join((item, attr))

        # Create multiplyDivide -----------------------------------------------
        md_name = root_null.replace('_null', '_cancel_md')
        md = maya.cmds.createNode('multiplyDivide', n=md_name)
        md_input1 = '.'.join((md, 'input1'))
        md_input2 = '.'.join((md, 'input2'))
        md_output = '.'.join((md, 'output'))
        cancel_attr = '.'.join((cancel_null, attr))

        maya.cmds.setAttr(md_input2, -1, -1, -1)

        attributes.connect_attributes([item_attr], [md_input1])
        attributes.connect_attributes([md_output], [cancel_attr])

    maya.cmds.undoInfo(closeChunk=True)

    return root_null


def add_cancel_nulls(items, cancel_attrs=('t',)):
    '''
    Add cancel nulls as parent of each given items
    '''
    maya.cmds.undoInfo(openChunk=True)
    root_nulls = []
    for item in items:
        root_nulls.append(add_cancel_null(item, cancel_attrs=cancel_attrs))

    maya.cmds.undoInfo(closeChunk=True)

    return root_nulls


def rig_items(
        items,
        shape_type='Circle',
        add_nulls=True,
        base_name='',
        direction=(0, 1, 0),
        scale=None,
        rig_mode='hierarchy',
        force_parent=None):
    '''
    Add a controller on given item
    '''
    if rig_mode not in lib.RIG_MODES:
        raise RuntimeError(
            "Queried rig_mode '{}' is not valid.".format(rig_mode))

    maya.cmds.undoInfo(openChunk=True)

    logger = logging.getLogger('rig_items')
    logger.setLevel(logging.INFO)

    logger.debug("items: '{}'".format(items))
    controllers = []
    item_parents = []
    if not items:
        return controllers

    for i, item in enumerate(items):
        logger.debug('{}- {}'.format(SPACE, item))

        # Get Matrix ----------------------------------------------------------
        matrix = maya.cmds.xform(item, query=True, ws=True, matrix=True)
        logger.debug("{}matrix: '{}'".format(SPACE * 2, matrix))
        # ----------------------------------------------------------------------

        # Get Parent ----------------------------------------------------------
        item_relatives = maya.cmds.listRelatives(item, p=True)
        item_parent = None
        if item_relatives:
            item_parent = item_relatives[0]
            logger.debug("{}item_parent: '{}'".format(SPACE * 2, item_parent))
            item_parents.append(item_parent)
        if force_parent:
            if not maya.cmds.objExists(force_parent):
                logger.error(
                    "Given force_parent '{}' doesn't exist".format(
                        force_parent))
            else:
                item_parent = force_parent
        # ----------------------------------------------------------------------

        # Get Controller shape scale size -------------------------------------
        #   Get join radius
        radius = 0.0
        if not scale:
            scale = (1, 1, 1)
            radius_attr = '{}.radius'.format(item)
            if maya.cmds.objExists(radius_attr):
                radius = maya.cmds.getAttr(radius_attr) * .666
                logger.info('{}radius: {}'.format(SPACE, radius))
                scale = [s * radius for s in scale]
        # ----------------------------------------------------------------------

        # Create controller ---------------------------------------------------
        # Create controller_name from item's name
        controller_name = item.replace('_skin', '')
        if controller_name == item:
            controller_name = controller_name.replace('_jnt', '')

        if base_name:
            controller_name = '_'.join((base_name, str(i)))
        logger.debug(
            "{}controller_name: '{}'".format(SPACE * 2, controller_name))

        anim_suffix = 'anim'

        logger.info(
            "{}direction: '{}'".format(SPACE * 2, direction))
        controller = create_controller(
            shape_type, direction=direction, scale=scale, name=controller_name,
            suffix=anim_suffix)
        logger.debug("{}controller: '{}'".format(SPACE * 2, controller))

        logger.info('{}Applying scale: {}...'.format(SPACE, scale))
        shapes.scale_shapes(controller, scale=scale)

        # Set controller Xform matrix -----------------------------------------
        maya.cmds.xform(controller, ws=True, matrix=matrix)
        # ----------------------------------------------------------------------

        # Parent Controller to Last controller --------------------------------
        if item_parent:
            if controllers and item_parent == items[-1]:
                logger.info(
                    "{}parenting controller '{}' to last controller '{}'..."
                    .format(
                        SPACE * 3, controller, controllers[-1]))
                controller = maya.cmds.parent(controller, controllers[-1])[0]
            else:
                if item_parent not in items:
                    logger.info(
                        "{}parenting controller '{}' to item_parent '{}'..."
                        .format(
                            SPACE * 3, controller, item_parent))
                    controller = maya.cmds.parent(controller, item_parent)[0]
        # ----------------------------------------------------------------------

        if add_nulls:
            null, controller = add_null(controller)

        controllers.append(controller)

    if len(items) != len(controllers):
        message = (
            'items ({}) and controllers ({}) have different indexes'
            .format(len(items), len(controllers)))
        logger.error(message)
        raise IndexError(message)

    for i, item in enumerate(items):
        controller = controllers[i]
        if 'hierarchy' in rig_mode:
            logger.info(
                "{}parenting item '{}' to controller '{}'...".format(
                    SPACE * 3, item, controller))
            maya.cmds.parent(item, controller)
            for attr in ('r', 'jo'):
                for axis in 'xyz':
                    maya.cmds.setAttr('{}.{}{}'.format(item, attr, axis), 0)
        if 'connection' in rig_mode:
            # Check if resetting item with a null is necessary-----------------
            reset_item = False
            for channel in 'trs':
                # translate, rotate, scale
                for axis in 'xyz':
                    attr = '{}.{}{}'.format(item, channel, axis)
                    value = maya.cmds.getAttr(attr)
                    tol = 0.0001
                    if not -1 * tol <= value <= tol:
                        logger.debug(
                            "{}attr '{}' is not null ({})".format(
                                SPACE * 4, attr, value))
                        reset_item = True
            if reset_item:
                logger.info("Adding null on item '{}'...".format(item))
                item_null, item = add_null(item)
                logger.info("Added item_null: '{}'".format(item_null))
            # ------------------------------------------------------------------

            # Connect Attributes ----------------------------------------------
            logger.debug("Connecting attributes...")
            for attr in 'trs':
                # translate, rotate, scale
                for axis in 'xyz':
                    maya.cmds.connectAttr(
                        '{}.{}{}'.format(controller, attr, axis),
                        '{}.{}{}'.format(item, attr, axis))
            # ------------------------------------------------------------------

        if 'point' in rig_mode:
            maya.cmds.pointConstraint(controller, item)
        if 'orient' in rig_mode:
            maya.cmds.orientConstraint(controller, item)
        if 'parent' in rig_mode:
            maya.cmds.parentConstraint(controller, item)

    maya.cmds.undoInfo(closeChunk=True)
    logger.debug("controllers: '{}'".format(controllers))

    return controllers
    # -------------------------------------------------------------------------


def create_snapped_controller():
    locators = create_items.create_snapped_locators()
    print 'locators: {}'.format(locators)
    if locators:
        for locator in locators:
            controller = create_controller(
                'LocatorThick',
                name=locator,
                suffix='anim',
                direction=(0, 1, 0),
                scale=(1, 1, 1))
            maya.cmds.parent(controller, locator, relative=True)
            display.set_color(controller, 'light blue')
    return locators


def lock_rig(lock=True):
    logger = logging.getLogger('lock_rig')
    logger.setLevel(logging.INFO)

    logger.info('Locking rig...')

    # Hide items
    # items_to_hide = maya.cmds.ls('*_skin', sn=True)
    # exceptions = maya.cmds.ls('*_hand?_skin', sn=True)
    # for item in items_to_hide:
    #     if item not in exceptions:
    #         maya.cmds.setAttr('{}.v'.format(item), 0, keyable=False)

    # Lock items
    items_to_lock = maya.cmds.ls('*_skin', '*_grp', '*_null', sn=True)
    for item in items_to_lock:
        logger.debug('{}item: {}'.format(SPACE, item))
        for channel in ('t', 'r', 's'):
            logger.debug('{}channel: {}'.format(SPACE * 2, channel))
            attr = '.'.join((item, channel))
            for axis in ('x', 'y', 'z'):
                full_attr = str(attr + axis)
                logger.debug(
                    "{}Locking full_attr: '{}'...".format(
                        SPACE * 3, full_attr))
                maya.cmds.setAttr(full_attr, lock=True)

    logger.info('{}Rig has been successfully Locked!'.format(SPACE))
