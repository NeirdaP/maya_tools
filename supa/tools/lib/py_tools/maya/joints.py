import logging
import maya.cmds

SPACE = ' ' * 4


def get_radius(item):
    logger = logging.getLogger('get_radius')
    logger.setLevel(logging.INFO)

    radius = 1.0  # default radius
    if maya.cmds.nodeType(item) == 'joint':
        return maya.cmds.getAttr('{}.radius'.format(item))
    else:
        logger.warning(
            "item '{}' is not a joint thus a default radius of 1.0 will be"
            " used.")
    return radius


def get_main_axis_old(item, tolerance=0.001):
    logger = logging.getLogger('get_main_axis')
    logger.setLevel(logging.INFO)

    main_axis = None
    translates = maya.cmds.xform(item, query=True, t=True)
    logger.debug('translates: {}'.format(translates))

    main_axis = [0, 0, 0]
    for i in range(len(main_axis)):
        if abs(translates[i]) > tolerance:
            main_axis[i] = translates[i] / abs(translates[i])

    logger.debug('main_axis: {}'.format(main_axis))

    return main_axis


def set_draw_style(items, state_index):
    """Set items' draw style"""

    logger = logging.getLogger('set_draw_style')
    logger.setLevel(logging.INFO)

    if state_index not in range(3):
        logger.error(
            'Invalid state_index {} to set draw style'.format(state_index))
        return False
    for item in items:
        maya.cmds.setAttr('{}.drawStyle'.format(item), state_index)


def valid_axis(axis):
    logger = logging.getLogger('valid_axis')
    logger.setLevel(logging.INFO)

    x, y, z = axis
    logger.debug('x: {}'.format(x))
    logger.debug('y: {}'.format(y))
    logger.debug('z: {}'.format(z))
    if x and not y and not z:
        return True
    elif not x and y and not z:
        return True
    elif not x and not y and z:
        return True
    else:
        return False


def get_smart_main_axis(main_item, ref_item):
    logger = logging.getLogger('get_smart_main_axis')
    logger.setLevel(logging.INFO)

    main_axis = get_main_axis([main_item, ref_item])
    valid_main_axis = valid_axis(main_axis)
    logger.debug('{}valid_main_axis: {}'.format(SPACE, valid_main_axis))
    if not valid_main_axis:
        logger.debug('{}main_item: {}'.format(SPACE * 2, main_item))

        main_duplicate = maya.cmds.duplicate(main_item, po=True)[0]
        ref_duplicate = maya.cmds.duplicate(ref_item, po=True)[0]
        maya.cmds.parent(ref_duplicate, main_duplicate)
        logger.debug('{}main_duplicate: {}'.format(SPACE * 2, main_duplicate))
        logger.debug('{}ref_duplicate: {}'.format(SPACE * 2, ref_duplicate))
        main_axis = get_main_axis([main_duplicate, ref_duplicate])
        logger.debug(
            '{}main_axis (from duplicate): {}'.format(SPACE * 2, main_axis))
        valid_main_axis = valid_axis(main_axis)
        maya.cmds.delete(main_duplicate, ref_duplicate)
    logger.debug('{}valid_main_axis: {}'.format(SPACE, valid_main_axis))
    if valid_main_axis:
        return main_axis
    else:
        logger.info('{}main_axis: {}'.format(SPACE * 2, main_axis))
        msg = (
            "Unable to get any valid main axis from ref_item '{}'."
            .format(ref_item))
        logger.error(msg)
        raise RuntimeError(msg)


def get_main_axis(items):
    logger = logging.getLogger('get_main_axis')
    logger.setLevel(logging.INFO)

    relatives = maya.cmds.listRelatives(
        items[1], parent=True, fullPath=True)
    parent_name = None
    if relatives:
        parent_name = relatives[0]
    logger.debug('parent_name: {}'.format(parent_name))

    logger.debug('items[0]: {}'.format(items[0]))
    listed_homonyms = maya.cmds.ls(items[0], long=True)
    root_item = ''

    chain_main_axis = [0, 0, 0]
    if listed_homonyms:
        if len(listed_homonyms) > 1:
            message = (
                "More than one listed_homonyms '{}'."
                .format(items[1], listed_homonyms))
            logger.error(message)
            return tuple(chain_main_axis)
        else:
            root_item = listed_homonyms[0]
    logger.debug('root_item: {}'.format(root_item))

    if not parent_name == root_item:
        message = (
            "Second item '{}' is not a child of first item '{}'."
            .format(items[1], root_item))
        logger.error(message)
        return tuple(chain_main_axis)
        # raise RuntimeError(message)

    translates = maya.cmds.getAttr('.'.join((items[1], 't')))[0]
    abs_translates = [abs(t) for t in translates]
    logger.debug('abs_translates:')
    max_value = max(abs_translates)
    for i, abs_translate in enumerate(abs_translates):
        logger.debug('    - translate [{}]: {}'.format(i, translates[i]))
        logger.debug('    - abs_translate [{}]: {}'.format(i, abs_translates))
        if abs_translate == max_value:
            chain_main_axis[i] = translates[i] / abs_translate

    logger.debug("chain_main_axis: {}".format(chain_main_axis))
    return tuple(chain_main_axis)


def mirror_joint(joint):
    '''
    Function that mirrors given joints and rename them appropriately
    '''
    logger = logging.getLogger('mirror_joint')
    logger.setLevel(logging.INFO)

    joints_to_mirror = [joint]
    relatives = maya.cmds.listRelatives(joint, ad=True)
    joints_to_mirror.extend(list(reversed(relatives)))
    logger.debug('joints_to_mirror: {}'.format(joints_to_mirror))

    mirrored_joints = maya.cmds.mirrorJoint(
        joint, mirrorYZ=True, mirrorBehavior=True)
    logger.debug('mirrored_joints: {}'.format(mirrored_joints))

    joints_to_mirror_length = len(joints_to_mirror)
    mirrored_joints_length = len(mirrored_joints)
    if joints_to_mirror_length != mirrored_joints_length:
        raise IndexError(
            'joints_to_mirror ({}) and mirrored joints ({}) have different '
            'lengths.'.format(joints_to_mirror_length, mirrored_joints_length))

    # Rename mirrored_joints
    logger.debug('Renaming mirrored_joints...')
    renamed_mirrored_joints = []
    replace_table = {'l': 'r', 'r': 'l'}
    for j, joint_name in enumerate(mirrored_joints):
        logger.debug('{}- {}'.format(SPACE, joint_name))
        name_parts = joint_name.split('_')
        for i, name_part in enumerate(name_parts):
            if name_part in replace_table:
                name_parts[i] = replace_table.get(name_part)

        joint_name_last_character = name_part[-1][-1]
        joints_to_mirror_last_character = joints_to_mirror[j][-1]
        logger.debug(
            '{}joint_name_last_character: {}'.format(
                SPACE * 2, joint_name_last_character))
        logger.debug(
            '{}joints_to_mirror_last_character: {}'.format(
                SPACE * 2, joints_to_mirror_last_character))
        if joint_name_last_character.isdigit():
            logger.debug(
                '{}- joint_name_last_character is digit'.format(SPACE * 2))
            if not joints_to_mirror_last_character.isdigit():
                name_parts[i] = name_parts[i][:-1]
            else:
                if joint_name_last_character != \
                        joints_to_mirror_last_character:
                    name_parts[i] = name_parts[i][:-1]

        new_name = '_'.join(name_parts)
        logger.debug('{}new_name: {}'.format(SPACE * 2, new_name))

        # Insert a 'mirrored' name part
        if new_name != joint_name and maya.cmds.objExists(new_name):
            name_parts.insert(-1, 'mirrored')
            new_name = '_'.join(name_parts)

        renamed_joint = maya.cmds.rename(joint_name, new_name)
        logger.debug('{}renamed_joint: {}'.format(SPACE * 2, renamed_joint))
        renamed_mirrored_joints.append(renamed_joint)

    return renamed_mirrored_joints


def unparent(item):
    """Unparent item and returns his previous parent's name."""
    logging.info('Unparenting item from its parent...')
    stored_item_parent = maya.cmds.listRelatives(item, p=True)
    logging.info('{}stored_item_parent: {}'.format(SPACE, stored_item_parent))
    maya.cmds.parent(item, world=True)
    return stored_item_parent

def orient_joint(
        args, maintainOffset=False,
        aimVector=(1, 0, 0),
        upVector=(0, 1, 0),
        worldUpVector=(0, 1, 0)):
    """
    orient_joint.

    aimConstraint(
        [target...] object ,
        [aimVector=[float, float, float]],
        [layer=string],
        [maintainOffset=boolean],
        [name=string],
        [offset=[float, float, float]],
        [remove=boolean],
        [skip=string],
        [targetList=boolean],
        [upVector=[float, float, float]],
        [weight=float],
        [weightAliasList=boolean],
        [worldUpObject=name],
        [worldUpType=string],
        [worldUpVector=[float, float, float]])
    """
    stored_selection = maya.cmds.ls(sl=True)
    maya.cmds.select(clear=True)
    maya.cmds.undoInfo(openChunk=True)
    try:
        item = None
        aim = None
        up = None
        if args:
            args_amount = len(args)
            item = args[0]
            if args_amount > 1:
                aim = args[1]
                if args_amount > 2:
                    up = args[2]
        else:
            logging.error('args: {}'.format(args))
            RuntimeError('Wrong args were passed.')
        logging.info('item: {}'.format(item))
        logging.info('aim: {}'.format(aim))
        logging.info('up: {}'.format(up))

        if not maya.cmds.objExists(item):
            raise RuntimeError('Please provide at least one joint to orient')

        is_joint = False
        if maya.cmds.objectType(item) == 'joint':
            is_joint = True

        if args_amount == 1 and is_joint:
            logging.info('Reorienting single joint...')
            for attr in ('r', 'jo'):
                full_attr = '.'.join([item, attr])
                logging.info(
                    'setting full_attr {} value to (0, 0, 0) ...'.format(
                        full_attr))
                maya.cmds.setAttr(full_attr, 0, 0, 0)
            return True

        if not maya.cmds.objExists(aim):
            raise RuntimeError(
                'Please provide at least two items to aim at each other')

        params_dict = {
            'maintainOffset': maintainOffset,
            'aimVector': aimVector,
            'upVector': upVector,
            'worldUpVector': worldUpVector,
        }
        if up:
            if maya.cmds.objExists(up):
                params_dict['worldUpType'] = 'object'
                params_dict['worldUpObject'] = up

        relatives_dict = {}
        for maya_obj in (item, aim, up):
            relatives_dict[maya_obj] = maya.cmds.listRelatives(maya_obj, ad=True)

        sequences = ((item, aim), (item, up), (aim, item), (up, item))
        parents_dict = {}
        for a, b in sequences:
            if a and relatives_dict[b]:
                if a in relatives_dict[b]:
                    parents_dict[a] = unparent(a)

        for child, parent in parents_dict.iteritems():
            logging.info(
                'child {} is now unparented and his parent {} has been stored'
                .format(child, parent))

        logging.info('Creating aimConstraint...')
        logging.info('params_dict:')
        for key, value in params_dict.iteritems():
            logging.info('{}- {}: {}'.format(SPACE, key, value))

        logging.info(
            'maya.cmds.aimConstraint({}, {}, **{}'.format(
                aim, item, params_dict))
        # return False
        aim_constraint = maya.cmds.aimConstraint(aim, item, **params_dict)
        logging.info('{}aim_constraint: {}'.format(SPACE, aim_constraint))

        maya.cmds.delete(aim_constraint)

        if parents_dict:
            for child, parent in parents_dict.iteritems():
                logging.info(
                    'Reparenting child {} to its previous parent {}...'.format(
                        child, parent))
                maya.cmds.parent(child, parent)

        if is_joint:
            logging.info("Resetting {}'s rotations...".format(item))
            maya.cmds.makeIdentity(item, apply=True, t=False, r=True, s=False)
        maya.cmds.select(stored_selection, replace=True)

    finally:
        maya.cmds.undoInfo(closeChunk=True)
