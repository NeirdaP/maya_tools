"""Rig Tools Module."""
import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import attributes, name, shapes
from supa.tools.lib.py_tools.maya import display, create_items, lib as maya_lib
from . import lib, shapes_lib_manager, curve_tools, create


SPACE = ' ' * 4


def create_controller(
        shape_type,
        name='new_controller',
        suffix='anim',
        direction=(0, 1, 0),
        scale=(1, 1, 1)):
    """Create Controller."""
    shapes_dicts = shapes_lib_manager.get_shape_dicts(shape_type)

    curve_item = curve_tools.build_curve(
        {shape_type: shapes_dicts}, direction=direction, scale=scale,
        name=name, suffix=suffix)

    logging.debug('curve_item: {}'.format(curve_item))
    return curve_item


def add_null(item, suffix='null'):
    """Add a null as a parent of the given item."""
    logging.debug('item: {}'.format(item))

    # Get parent_name ---------------------------------------------------------
    parent_name = ''
    parents = maya.cmds.listRelatives(item, parent=True)
    if parents:
        parent_name = parents[0]
    logging.debug('parent_name: {}'.format(parent_name))
    # -------------------------------------------------------------------------

    # Get null_name -----------------------------------------------------------
    null_name = name.resolve_name('_'.join((item, suffix)))
    logging.debug('null_name: {}'.format(null_name))
    # -------------------------------------------------------------------------

    # Create null -------------------------------------------------------------
    new_null = maya.cmds.createNode('transform', n=null_name)
    logging.debug('new_null: {}'.format(new_null))

    matrix = maya.cmds.xform(item, q=True, ws=True, matrix=True)
    maya.cmds.xform(new_null, ws=True, matrix=matrix)

    if parent_name:
        new_null = maya.cmds.parent(new_null, parent_name, absolute=True)[0]
        logging.debug('new_null (after rename): {}'.format(new_null))

    item_renamed = maya.cmds.parent(item, new_null)[0]
    logging.debug('item_renamed: {}'.format(item_renamed))

    if maya.cmds.objectType(item_renamed) == 'joint':
        for channel in ('r', 'jo'):
            for axis in 'xyz':
                maya.cmds.setAttr(
                    '{}.{}{}'.format(item_renamed, channel, axis), 0)

    logging.debug('new_null: {}'.format(new_null))
    # -------------------------------------------------------------------------

    return new_null, item_renamed


def add_nulls(items):
    """Add nulls as parent of each given items."""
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
    """Add a cancel null as parent of the given item."""
    maya.cmds.undoInfo(openChunk=True)
    root_null = None
    try:
        # root_null = add_null(item, 'root_null')
        root_null, item = add_null(item, 'root_null')
        logging.debug('root_null: {}'.format(root_null))

        # cancel_null = add_null(item, 'cancel_null')
        cancel_null, item = add_null(item, 'cancel_null')
        logging.debug('cancel_null: {}'.format(cancel_null))

        for attr in cancel_attrs:
            logging.debug('{}connecting attr {}...'.format(SPACE, attr))
            item_attr = '.'.join((item, attr))

            # Create multiplyDivide -------------------------------------------
            md_name = root_null.replace('_null', '_cancel_md')
            md = maya.cmds.createNode('multiplyDivide', n=md_name)
            md_input1 = '.'.join((md, 'input1'))
            md_input2 = '.'.join((md, 'input2'))
            md_output = '.'.join((md, 'output'))
            cancel_attr = '.'.join((cancel_null, attr))

            maya.cmds.setAttr(md_input2, -1, -1, -1)

            attributes.connect_attributes([item_attr], [md_input1])
            attributes.connect_attributes([md_output], [cancel_attr])
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return root_null, item


def add_cancel_nulls(items, cancel_attrs=('t',)):
    """Add cancel nulls as parent of each given items."""
    maya.cmds.undoInfo(openChunk=True)
    try:
        root_nulls = []
        renamed_items = []
        for item in items:
            root_null, item = add_cancel_null(item, cancel_attrs=cancel_attrs)
            root_nulls.append(root_null)
            renamed_items.append(item)
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return root_nulls, renamed_items


def rig_items(
        items,
        shape_preset=lib.DEFAULT_CONTROLLER,
        add_nulls=True,
        base_name='',
        direction=lib.DEFAULT_DIRECTION,
        scale=None,
        rig_mode=lib.RIG_MODES[0],
        force_parent=None):
    """Add a controller on given item."""
    if rig_mode not in lib.RIG_MODES:
        raise RuntimeError(
            "Queried rig_mode '{}' is not valid.".format(rig_mode))

    maya.cmds.undoInfo(openChunk=True)
    logging.debug('rigging {} items...'.format(len(items)))
    controllers = []
    followers = []
    try:
        logging.debug("items: '{}'".format(items))

        item_parents = []
        if not items:
            return controllers

        for i, item in enumerate(items):
            logging.debug('{}- {}'.format(SPACE, item))

            # Get Matrix ------------------------------------------------------
            matrix = maya.cmds.xform(item, query=True, ws=True, matrix=True)
            logging.debug("{}matrix: '{}'".format(SPACE * 2, matrix))
            # -----------------------------------------------------------------

            # Get Parent ------------------------------------------------------
            item_relatives = maya.cmds.listRelatives(item, p=True)
            logging.debug('Detecting item_parent...')
            item_parent = None
            if item_relatives:
                item_parent = item_relatives[0]
                item_parents.append(item_parent)
            if force_parent:
                if not maya.cmds.objExists(force_parent):
                    raise NameError(
                        "Given force_parent '{}' doesn't exist.".format(
                            force_parent))
                item_parent = force_parent
            logging.debug("{}item_parent: '{}'".format(SPACE * 2, item_parent))
            # -----------------------------------------------------------------

            # Get Controller shape scale size ---------------------------------
            #   Get join radius
            logging.debug(
                '{}Setting radius to default size...'.format(SPACE * 2))
            radius = lib.DEFAULT_SIZE
            logging.debug('{}radius: {}'.format(SPACE * 3, radius))

            logging.debug('{}Getting radius from item...'.format(SPACE * 2))
            radius_attr = '{}.radius'.format(item)
            if maya.cmds.objExists(radius_attr):
                radius = maya.cmds.getAttr(radius_attr)
            else:
                logging.debug(
                    '{}radius_attr {} does not exist.'.format(
                        SPACE * 3, radius_attr))
            logging.debug('{}radius: {}'.format(SPACE * 3, radius))
            logging.debug('{}Dividing radius by 2...'.format(SPACE * 3))
            new_radius = radius * .6
            logging.debug('{}new_radius: {}'.format(SPACE * 4, new_radius))

            logging.debug('scale: {}'.format(scale))
            if not scale:
                scale = tuple(maya_lib.DEFAULT_SCALE)

            new_scale = []
            if scale != maya_lib.DEFAULT_SCALE:
                logging.debug('{}scale is not default.'.format(SPACE * 4))
                for s in scale:
                    logging.debug('{}value = s ({}) * new_radius ({})'.format(
                        SPACE * 3, s, new_radius))
                    value = s * new_radius
                    logging.debug('{}value: {}'.format(SPACE * 4, value))
                    new_scale.append(value)
                # scale = [s * new_radius for s in scale]
            else:
                new_scale = tuple(maya_lib.DEFAULT_SCALE)
            logging.debug('new_scale: {}'.format(new_scale))
            # -----------------------------------------------------------------

            # Create controller -----------------------------------------------
            # Create controller_name from item's name
            item_short = name.get_item_short_name(item)
            controller_name = item_short.replace('_skin', '')
            if controller_name == item_short:
                controller_name = controller_name.replace('_jnt', '')

            if base_name:
                controller_name = '_'.join((base_name, str(i + 1)))
            logging.debug(
                "{}controller_name: '{}'".format(SPACE * 2, controller_name))

            anim_suffix = 'anim'

            logging.debug(
                "{}direction: '{}'".format(SPACE * 2, direction))

            controller = create.create_preset_curve(
                shape_preset=shape_preset,
                transform_type=lib.DEFAULT_TRANSFORM_TYPE,
                shape_direction=direction,
                scale=new_scale,
                name='_'.join([controller_name, anim_suffix]))
            logging.debug("{}controller: '{}'".format(SPACE * 2, controller))

            # Set controller Xform matrix -------------------------------------
            maya.cmds.xform(controller, ws=True, matrix=matrix)
            # -----------------------------------------------------------------

            # Parent Controller to Last controller ----------------------------
            reparent = True
            if reparent and item_parent:
                last_item_short = name.get_item_short_name(items[i-1])
                logging.debug(
                    "{}item_parent '{}' is declared.".format(
                        SPACE * 2, item_parent))
                logging.debug(
                    '{}controllers: {}'.format(SPACE * 2, controllers))
                logging.debug(
                    '{}item_parent: {}'.format(SPACE * 2, item_parent))
                logging.debug(
                    '{}last_item_short: {}'.format(SPACE * 2, last_item_short))
                if controllers and item_parent == last_item_short:
                    logging.debug(
                        "{}parenting controller '{}' to last controller '{}'..."
                        .format(
                            SPACE * 3, controller, controllers[-1]))
                    controller = maya.cmds.parent(
                        controller, controllers[-1])[0]
                else:
                    if item_parent not in items:
                        logging.debug(
                            "{}parenting controller '{}' to item_parent '{}'..."
                            .format(
                                SPACE * 3, controller, item_parent))
                        controller = maya.cmds.parent(
                            controller, item_parent)[0]
            # -----------------------------------------------------------------

            if add_nulls:
                null, controller = add_null(controller)

            controllers.append(controller)

        if len(items) != len(controllers):
            message = (
                'items ({}) and controllers ({}) have different indexes'
                .format(len(items), len(controllers)))
            logging.error(message)
            raise IndexError(message)

        for i, item in enumerate(items):
            item_short = name.get_item_short_name(item)
            if len(maya.cmds.ls(item_short)) > 1:
                raise NameError(
                    "More than on item has short name: '{}'".format(
                        item_short))
            controller = controllers[i]
            if 'hierarchy' in rig_mode:
                logging.debug(
                    "{}parenting item_short '{}' to controller '{}'...".format(
                        SPACE * 3, item_short, controller))
                item_short = maya.cmds.parent(item_short, controller)[0]
                for attr in ('r', 'jo'):
                    for axis in 'xyz':
                        maya.cmds.setAttr(
                            '{}.{}{}'.format(item_short, attr, axis), 0)
            if 'connection' in rig_mode:
                # Check if resetting item with a null is necessary-------------
                reset_item = False
                for channel in 'trs':
                    # translate, rotate, scale
                    for axis in 'xyz':
                        attr = '{}.{}{}'.format(item_short, channel, axis)
                        value = maya.cmds.getAttr(attr)
                        tol = 0.0001
                        if not -1 * tol <= value <= tol:
                            logging.debug(
                                "{}attr '{}' is not null ({})".format(
                                    SPACE * 4, attr, value))
                            reset_item = True
                if reset_item:
                    logging.debug(
                        "Adding null on item_short '{}'...".format(item_short))
                    item_null, item_short = add_null(item_short)
                    logging.debug("Added item_null: '{}'".format(item_null))
                # -------------------------------------------------------------

                # Connect Attributes ------------------------------------------
                logging.debug("Connecting attributes...")
                for attr in 'trs':
                    # translate, rotate, scale
                    for axis in 'xyz':
                        maya.cmds.connectAttr(
                            '{}.{}{}'.format(controller, attr, axis),
                            '{}.{}{}'.format(item_short, attr, axis))
                # -------------------------------------------------------------

            if 'point' in rig_mode:
                maya.cmds.pointConstraint(controller, item_short)
            if 'orient' in rig_mode:
                maya.cmds.orientConstraint(controller, item_short)
            if 'parent' in rig_mode:
                logging.debug(
                    'Creating parentConstraint {} -> {}'.format(
                        controller, item_short))
                maya.cmds.parentConstraint(controller, item_short)
            long_list = maya.cmds.ls(item_short, long=True)
            if len(long_list) != 1:
                raise RuntimeError(
                    'More than one item long name found for name: {}'.format(
                        item_short))
            item_long = long_list[0]
            followers.append(item_long)
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    logging.debug("controllers: '{}'".format(controllers))
    return controllers, followers


def joints_from_cvs(long_name_curve, parent=False):
    """
    joints_from_cvs.

    Create a join chain with one joint per control vertex on the input crv.
    """
    logging.info('long_name_curve: {}'.format(long_name_curve))
    if not maya.cmds.objExists(long_name_curve):
        raise RuntimeError('Given curve does not exist.')

    curve = long_name_curve.split('|')[-1]
    logging.info('curve: {}'.format(curve))

    joints = []
    cvs = maya.cmds.ls('{}.cv[*]'.format(curve), flatten=True)
    maya.cmds.select(clear=True)
    for i, cv in enumerate(cvs):
        position = maya.cmds.xform(cv, q=True, ws=True, t=True)
        if not parent:
            maya.cmds.select(clear=True)
        joint = maya.cmds.joint(p=position, name='{}_{}_skin'.format(curve, i))
        joints.append(joint)

    logging.info('joints:')
    for joint in joints:
        logging.info('{}- {}'.format(SPACE, joint))
    return joints


def rig_curve(long_name_curve):
    """
    Rig Curve.

    Create controllers for each control vertex of the input crv.
    """
    joints = joints_from_cvs(long_name_curve)
    rig_items(joints)


def create_snapped_controller():
    """Create Snapped Controller."""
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
    """Lock Rig."""
    logging.info('Locking rig...')

    # Hide items
    # items_to_hide = maya.cmds.ls('*_skin', sn=True)
    # exceptions = maya.cmds.ls('*_hand?_skin', sn=True)
    # for item in items_to_hide:
    #     if item not in exceptions:
    #         maya.cmds.setAttr('{}.v'.format(item), 0, keyable=False)

    # Lock items
    suffixes = ('skin', 'grp', 'null', 'ribbonJnt')
    items_to_lock = maya.cmds.ls(['*_{}'.format(sx) for sx in suffixes], sn=True)
    for item in items_to_lock:
        logging.debug('{}item: {}'.format(SPACE, item))
        for channel in ('t', 'r', 's'):
            logging.debug('{}channel: {}'.format(SPACE * 2, channel))
            attr = '.'.join((item, channel))
            for axis in ('x', 'y', 'z'):
                full_attr = str(attr + axis)
                logging.debug(
                    "{}Locking full_attr: '{}'...".format(
                        SPACE * 3, full_attr))
                maya.cmds.setAttr(full_attr, lock=True)

    logging.info('{}Rig has been successfully Locked!'.format(SPACE))
