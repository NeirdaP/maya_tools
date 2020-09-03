import logging
import maya.cmds as mc
from smks_core.utils.maya import attributes, decorators, display
from smks_core.utils.maya import lib as maya_lib, references
from smks_core.rigging import lib, create, rig_tools

SPACE = ' ' * 4
LINE = '-' * 80


def delete_alembic_nodes():
    mc.delete(mc.ls(type='AlembicNode'))


@decorators.undoable
def save_declination(declination_name, base_name='ace'):

    # name.rename_hik(base_name, declination_name)

    ref_nodes = references.get_references(2)
    logging.info('ref_nodes: {}'.format(ref_nodes))
    for ref_node in ref_nodes:
        logging.info("{}- {}".format(SPACE, ref_node))
        logging.info("{}Looking for '{}' in ref node's name...".format(
            SPACE * 2, base_name))
        if declination_name in ref_node:
            # references.rename_reference(
            #     ref_node, search='{}_'.format(declination_name), replace='')
            references.import_reference(ref_node)
        else:
            references.remove_reference(ref_node)


def get_scale_factor(jnt, scale_factor=1):
    radius_attr = '{}.radius'.format(jnt)
    if mc.objExists(radius_attr):
        scale_factor = mc.getAttr(radius_attr)
    return scale_factor


def get_input_name(jnt):
    return '{}_input_jnt'.format(jnt)


def get_anim_input_null_name(jnt):
    return '{}_anim_input_null'.format(jnt)


def get_anim_null_name(jnt):
    return '{}_anim_null'.format(jnt)


def get_anim_name(jnt):
    return '{}_anim'.format(jnt)


def get_anim_output_name(jnt):
    return '{}_anim_output_jnt'.format(jnt)


def get_ik_name(jnt):
    return '{}_ik_jnt'.format(jnt)


def get_system_grp(grp_name):
    if not mc.objExists(grp_name):
        grp = mc.createNode('transform', n=grp_name)
        if grp in ('setup_grp', 'anim_grp'):
            grp = mc.parent(grp, 'root')
        else:
            if 'system_grp' in grp_name:
                setup_grp = get_system_grp('setup_grp')
                mc.parent(grp, setup_grp)
            elif 'anim_grp' in grp_name:
                anim_grp = get_system_grp('anim_grp')
                mc.parent(grp, anim_grp)
        return grp
    return grp_name


def create_joint(name):
    mc.select(clear=True)
    return mc.joint(n=name)


def parent_like_jnt(item, jnt, callback=None, alt_callback=None):
    """
    Parent item like jnt, or any alternative parent baced on callback's output
    """
    jnt_parent = mc.listRelatives(jnt, p=True, type='transform')[0]
    if callback or alt_callback:
        item_parent = callback(jnt_parent)
        if mc.objExists(item_parent):
            logging.debug("Parenting '{}' to '{}'".format(item, item_parent))
            item = mc.parent(item, item_parent)[0]
        else:
            if not alt_callback:
                raise RuntimeError(
                    'Unable to find proper parent for {}'.format(item))
            alt_parent = alt_callback(jnt_parent)
            logging.debug("Parenting '{}' to '{}' (alt parent)".format(
                item, alt_parent))
            item = mc.parent(item, alt_parent)[0]
    else:
        item = mc.parent(item, jnt_parent)[0]
    return item


def place_like_jnt(item, jnt):
    for attr in ('t', 'r', 's', 'jo'):
        src_attr = '{}.{}'.format(jnt, attr)
        dest_attr = '{}.{}'.format(item, attr)
        if mc.objExists(src_attr):
            value = mc.getAttr(src_attr)[0]
            if mc.objExists(dest_attr):
                mc.setAttr(dest_attr, *value)


def mimic_matrix(src_item, dest_itemn):
    matrix = mc.xform(src_item, q=True, ws=True, matrix=True)
    logging.debug('Applying matrix {} from {} on dest_itemn {}...'.format(
        matrix, src_item, dest_itemn))
    mc.xform(dest_itemn, ws=True, matrix=matrix)


def mimic_radius(item, jnt, attr='radius'):
    return mc.setAttr(
        '{}.{}'.format(item, attr), mc.getAttr('{}.{}'.format(jnt, attr)))


def break_input_connections(item):
    for attr in [
            '.'.join([item, at]) for at in maya_lib.XFORM_ATTRIBUTES]:
        attributes.break_connections(attr)
    for attr in [
            '.'.join([item, at]) for at in 'trs']:
        attributes.break_connections(attr)


def get_item_side(item):
    if 'Right' in item and 'Left' in item:
        raise RuntimeError('Unable to detect side of item {}'.format(item))
    elif 'Right' in item:
        return 'r'
    elif 'Left' in item:
        return 'l'
    elif 'Reference' in item or 'Hips' in item or 'Head' in item:
        return 'special'
    else:
        return 'c'


def get_children(item):
    return mc.listRelatives(item, c=True, type='transform')


def get_all_ancestors(item):
    """Return a list of all ancestors of given item."""
    ancestors = []
    if item:
        ancestors = mc.listRelatives(item, p=True)
        if ancestors is not None:
            ancestor = ancestors[0]
            logging.debug('{} ancestor is: {}'.format(item, ancestor))
            grand_ancestors = get_all_ancestors(ancestor)
            if grand_ancestors is not None:
                ancestors += grand_ancestors
    if ancestors:
        logging.debug(LINE)
        logging.debug('{} ancestors:'.format(item))
        for ancestor in ancestors:
            logging.debug('{}- {}'.format(SPACE, ancestor))

        return ancestors


def connect_items(input_jnt, anim_null, anim_output, jnt):
    for attr in ('t', 'r', 's'):
        input_attr = '{}.{}'.format(input_jnt, attr)
        null_attr = '{}.{}'.format(anim_null, attr)
        anim_output_attr = '{}.{}'.format(anim_output, attr)
        dest_attr = '{}.{}'.format(jnt, attr)
        mc.connectAttr(input_attr, null_attr)
        mc.connectAttr(anim_output_attr, dest_attr)


def ik_fk_blend(ik_jnt, anim_output, jnt):
    ik_switch_attrs = []
    for attr in 'trs':
        blend = mc.createNode('blendColors', n='{}_{}_blend'.format(jnt, attr))
        mc.connectAttr('{}.{}'.format(ik_jnt, attr), '{}.color1'.format(blend))
        mc.connectAttr(
            '{}.{}'.format(anim_output, attr), '{}.color2'.format(blend))
        mc.connectAttr(
            '{}.output'.format(blend), '{}.{}'.format(jnt, attr), force=True)
        ik_switch_attrs.append('{}.blender'.format(blend))
    return ik_switch_attrs


def create_fk_pv(jnts, base_name):
    if len(jnts) != 3:
        raise RuntimeError('Please provide 3 joints.')

    length1 = mc.getAttr('{}.tx'.format(jnts[1]))
    length2 = mc.getAttr('{}.tx'.format(jnts[2]))
    scale_factor = mc.getAttr('{}.radius'.format(jnts[1]))

    system_grp = get_system_grp('{}_system_grp'.format(base_name))
    middle_loc = create.create_item(
        shape_type='locator',
        scale=(1,) * 3,
        name='{}_fk_middle_loc'.format(base_name))
    fk_pv = create.create_item(
        shape_type='locator',
        scale=(1,) * 3,
        name='{}_fk_pv'.format(base_name))
    fk_pv = mc.parent(fk_pv, middle_loc)[0]
    place_like_jnt(middle_loc, jnts[0])
    pt_const = mc.pointConstraint(jnts[0], jnts[2], middle_loc)[0]
    weight_aliases = mc.pointConstraint(pt_const, q=True, wal=True)
    logging.debug('{}weight_aliases:'.format(SPACE * 2))
    for alias, weight in zip(weight_aliases, [abs(length2), abs(length1)]):
        logging.debug('{}- {}: {}'.format(SPACE * 2, alias, weight))
        mc.setAttr('{}.{}'.format(pt_const, alias), weight)

    mc.aimConstraint(
        jnts[1], middle_loc, w=1, aimVector=(1, 0, 0), upVector=(0, 1, 0),
        worldUpType='object', worldUpObject=jnts[0], mo=False)
    middle_loc = mc.parent(middle_loc, system_grp)[0]

    offset = length1 + length2
    mc.setAttr('{}.tx'.format(fk_pv), abs(offset))
    fk_pv_shape = mc.listRelatives(fk_pv, s=True)[0]
    mc.setAttr('{}.localScale'.format(fk_pv_shape), *(scale_factor, ) * 3)

    return fk_pv


def create_ik_pv(fk_pv, base_name):
    matrix = mc.xform(fk_pv, q=True, ws=True, matrix=True)
    ik_pv_name = fk_pv.replace('fk_', 'ik_')
    fk_pv_shape = mc.listRelatives(fk_pv, s=True)[0]
    scale_factor = mc.getAttr('{}.lsx'.format(fk_pv_shape))
    ik_pv = rig_tools.create_controller(
        'Sphere',
        name=ik_pv_name,
        suffix='anim',
        direction=(1, 0, 0),
        scale=(scale_factor,) * 3)
    null = mc.createNode('transform', n='{}_null'.format(ik_pv))
    anim_grp = get_system_grp('{}_anim_grp'.format(base_name))
    null = mc.parent(null, anim_grp)[0]
    ik_pv = mc.parent(ik_pv, null)[0]
    mc.xform(null, ws=True, matrix=matrix)
    return ik_pv


def create_ik_switch(side, parent_anim, jnt_switches):
    attr_name = 'fk_ik_{}'.format(side)
    if side in parent_anim:
        attr_name = 'fk_ik'
    switch_attr = attributes.add_attr(
        parent_anim,
        attr_type='double',
        ln=attr_name,
        min_value=0,
        max_value=10)
    mult = mc.createNode(
        'multDoubleLinear', n='{}_{}_ik_fk_mult'.format(side, parent_anim))
    mc.connectAttr(switch_attr, '{}.input1'.format(mult))
    mc.setAttr('{}.input2'.format(mult), 0.1)
    mult_attr = '{}.output'.format(mult)

    for triple_switches in jnt_switches:
        logging.debug('{}triple_switches: {}'.format(SPACE, triple_switches))
        for jnt_switch in triple_switches:
            logging.debug('{}jnt_switch: {}'.format(SPACE * 2, jnt_switch))
            logging.debug('{}Connecting: {} -> {}'.format(
                SPACE * 3, mult_attr, jnt_switch))
            mc.connectAttr(mult_attr, jnt_switch)
    return switch_attr


def rig_ik_chain(ik_jnts, ik_pv, base_name):
    root_jnt, middle_jnt, end_jnt = ik_jnts
    logging.debug('root_jnt: {}'.format(root_jnt))
    logging.debug('middle_jnt: {}'.format(middle_jnt))
    logging.debug('end_jnt: {}'.format(end_jnt))

    ik_handle_name = '{}_ik_handle'.format(end_jnt)
    ik_handle, effector = mc.ikHandle(
        solver='ikRPsolver', sj=root_jnt, ee=end_jnt, n=ik_handle_name)
    logging.debug('{}ik_handle: {}'.format(SPACE, ik_handle))

    scale_factor = get_scale_factor(end_jnt)

    anim = rig_tools.create_controller(
        'Cube',
        name='{}_ik'.format(end_jnt),
        suffix='anim',
        direction=(1, 0, 0),
        scale=(scale_factor,) * 3)

    anim_grp = get_system_grp('{}_anim_grp'.format(base_name))

    null = mc.createNode('transform', n='{}_null'.format(anim))
    null = mc.parent(null, anim_grp)[0]
    anim = mc.parent(anim, null)[0]

    position = mc.xform(end_jnt, q=True, ws=True, t=True)
    mc.xform(null, ws=True, t=position)

    matrix_source = end_jnt
    if 'Foot' in anim:
        matrix_source = null
    # matrix = mc.xform(matrix_source, q=True, ws=True, matrix=True)
    # mc.xform(anim, ws=True, matrix=matrix)
    mimic_matrix(matrix_source, anim)

    logging.debug('ik_handle: {}'.format(ik_handle))
    if ik_handle is None:
        raise RuntimeError('No ikHandle')
    logging.debug('anim: {}'.format(anim))
    ik_handle = mc.parent(ik_handle, anim, absolute=True)[0]
    mc.poleVectorConstraint(ik_pv, ik_handle)

    mc.setAttr('{}.v'.format(ik_handle), False)

    return ik_handle, anim


def rig_ik_hand(hand_jnt, anim):
    hand_offset = mc.getAttr('{}.t'.format(hand_jnt))[0]
    # offset = [a * b for a, b in zip(main_axis, hand_offset)]
    # logging.info('{}offset: {}'.format(SPACE, offset))

    end_jnt = create_joint('{}_end'.format(hand_jnt))
    place_like_jnt(end_jnt, hand_jnt)
    end_jnt = mc.parent(end_jnt, hand_jnt)[0]
    mc.setAttr('{}.t'.format(end_jnt), *hand_offset)
    ik_handle, effector = mc.ikHandle(
        solver='ikSCsolver', sj=hand_jnt, ee=end_jnt, n='{}_ik_handle'.format(
            end_jnt))
    logging.debug('{}ik_handle: {}'.format(SPACE, ik_handle))
    logging.debug('{}effector: {}'.format(SPACE, effector))
    ik_handle = mc.parent(ik_handle, anim, absolute=True)[0]
    mc.setAttr('{}.v'.format(ik_handle), False)


def connect_foot_roll_bank(
        foot_roll, foot_bank, heel_rf, ball_rf, in_rf, out_rf, base_name):
    settings = {
        foot_roll: (
            ('colorIfTrue', heel_rf, 'x'), ('colorIfFalse', ball_rf, 'z')
        ),
        foot_bank: (
            ('colorIfTrue', out_rf, 'z'), ('colorIfFalse', in_rf, 'z')
        ),
    }
    for attr, attr_settings in settings.iteritems():
        attr_name = attr.split('.')[-1]
        for src, rf, dest in attr_settings:
            if 'True' in src:
                dest_name = 'pos'
            elif 'False' in src:
                dest_name = 'neg'
            core_name = '_'.join([base_name, dest_name, attr_name])
            cnd = mc.createNode('condition', n='{}_cnd'.format(core_name))
            mc.setAttr('{}.operation'.format(cnd), 2)
            mc.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)
            mult = mc.createNode(
                'multDoubleLinear', n='{}_cnd'.format(core_name))
            mc.connectAttr(attr, '{}.firstTerm'.format(cnd))
            mc.connectAttr(attr, '{}.{}R'.format(cnd, src))
            mc.connectAttr(
                '{}.outColorR'.format(cnd), '{}.input1'.format(mult))

            if attr == foot_bank and 'Right' in base_name:
                mc.setAttr('{}.input2'.format(mult), 1)
            else:
                mc.setAttr('{}.input2'.format(mult), -1)
            mc.connectAttr('{}.output'.format(mult), '{}.r{}'.format(rf, dest))


def rig_ik_foot(foot_ik_jnts, ik_handle, anim):
    logging.debug('foot_ik_jnts: {}'.format(SPACE, foot_ik_jnts))
    foot_jnt, toes_jnt, end_jnt = foot_ik_jnts
    logging.debug('{}foot_jnt: {}'.format(SPACE, foot_jnt))
    logging.debug('{}toes_jnt: {}'.format(SPACE, toes_jnt))
    logging.debug('{}end_jnt: {}'.format(SPACE, end_jnt))

    base_name = foot_jnt.replace('_ik_jnt', '')

    # Create Ik Handles
    toes_ik_handle, toes_effector = mc.ikHandle(
        solver='ikSCsolver', sj=foot_jnt, ee=toes_jnt, n='{}_ik_handle'.format(
            toes_jnt))
    end_ik_handle, end_effector = mc.ikHandle(
        solver='ikSCsolver', sj=toes_jnt, ee=end_jnt, n='{}_ik_handle'.format(
            end_jnt))
    logging.debug('{}toes_ik_handle: {}'.format(SPACE, toes_ik_handle))
    logging.debug('{}toes_effector: {}'.format(SPACE, toes_effector))
    logging.debug('{}end_ik_handle: {}'.format(SPACE, end_ik_handle))
    logging.debug('{}end_effector: {}'.format(SPACE, end_effector))

    # Set Handles Visibility
    for handle in (ik_handle, toes_ik_handle, end_ik_handle):
        mc.setAttr('{}.v'.format(handle), False)

    # Create Reverse Foot Joints
    rf_jnts = []
    for jnt in (foot_jnt, toes_jnt, end_jnt):
        rf_jnt = create_joint('{}_rf'.format(jnt))
        mimic_matrix(jnt, rf_jnt)
        mc.makeIdentity(rf_jnt, apply=True)
        rf_jnts.append(rf_jnt)
    foot_rf, toes_rf, end_rf = rf_jnts

    ball_rf = mc.duplicate(
        toes_rf, n=toes_rf.replace('ToeBase', 'FootBall'), po=True)[0]

    # Create ground joints
    rf_jnts = []
    rf_inv_jnts = []
    for name in ('Swing', 'Heel', 'In', 'Out'):
        rf_jnt = create_joint('{}{}_rf'.format(foot_jnt, name))
        rf_inv_jnt = create_joint('{}{}_inv_rf'.format(foot_jnt, name))
        rf_inv_jnt = mc.parent(rf_inv_jnt, rf_jnt, r=True)[0]
        # mc.setAttr('{}.jox'.format(rf_jnt), 180)
        rf_inv_jnts.append(rf_inv_jnt)
        rf_jnts.append(rf_jnt)
    swing_rf, heel_rf, in_rf, out_rf = rf_jnts
    swing_inv_rf, heel_inv_rf, in_inv_rf, out_inv_rf = rf_inv_jnts
    # Place Heel
    position = mc.xform(foot_jnt, q=True, ws=True, t=True)
    mc.xform(heel_rf, ws=True, t=(position[0], 0, position[2]))
    heel_rf = mc.parent(heel_rf, anim)[0]

    # Place Swing
    position = mc.xform(toes_jnt, q=True, ws=True, t=True)
    mc.xform(swing_rf, ws=True, t=(position[0], 0, position[2]))

    swing_rf = mc.parent(swing_rf, heel_inv_rf)[0]

    # Place In
    in_rf = mc.parent(in_rf, swing_inv_rf, r=True)[0]

    # Place Out
    out_rf = mc.parent(out_rf, swing_inv_rf, r=True)[0]
    out_rf = mc.parent(out_rf, in_inv_rf)[0]

    end_rf = mc.parent(end_rf, out_inv_rf)[0]

    toes_rf = mc.parent(toes_rf, end_rf, absolute=True)[0]
    ball_rf = mc.parent(ball_rf, end_rf, absolute=True)[0]
    foot_rf = mc.parent(foot_rf, ball_rf, absolute=True)[0]

    ik_handle = mc.parent(ik_handle, foot_rf, absolute=True)[0]
    toes_ik_handle = mc.parent(toes_ik_handle, ball_rf, absolute=True)[0]
    end_ik_handle = mc.parent(end_ik_handle, toes_rf, absolute=True)[0]
    # end_rf = mc.parent(end_rf, anim, absolute=True)[0]

    # Create Reverse Foot Attributes
    attributes.add_separator(anim, 'foot_ctrls')
    attrs = []
    connections = (
        ('foot_roll', None, 'rz'),
        ('foot_swing', None, 'ry'),
        ('foot_bank', None, ''),
        ('toe_tip', end_rf, 'rz'),
        ('toe_flex', toes_rf, 'rz'),
        ('toe_bend', toes_rf, 'ry'),
        ('toe_twist', toes_rf, 'rx'),

    )
    for attr_name, rf, dest_attr in connections:
        attr = attributes.add_attr(
            anim,
            attr_type='double',
            ln=attr_name,
            min_value=-180,
            max_value=180)
        attrs.append(attr)
        if rf:
            mc.connectAttr(attr, '{}.{}'.format(rf, dest_attr))
    foot_roll, foot_swing, foot_bank = attrs[:3]
    toe_tip, toe_flex, toe_bend, toe_swing = attrs[3:]

    if 'Left' in base_name:
        mc.connectAttr(foot_swing, '{}.ry'.format(swing_rf))
    else:
        mult = mc.createNode(
            'multDoubleLinear',
            n='{}_swing_inv_mult'.format(base_name))
        mc.connectAttr(foot_swing, '{}.input1'.format(mult))
        mc.setAttr('{}.input2'.format(mult), -1)
        mc.connectAttr('{}.output'.format(mult), '{}.ry'.format(swing_rf))

    connect_foot_roll_bank(
        foot_roll, foot_bank, heel_rf, ball_rf, in_rf, out_rf, base_name)

    settings = (
        ['heel_offset', heel_rf, heel_inv_rf, 'z'],
        ['in_offset', in_rf, in_inv_rf, 'x'],
        ['out_offset', out_rf, out_inv_rf, 'x'])
    anim_null = mc.listRelatives(anim, p=True)[0]
    attributes.add_separator(anim_null, 'reverse_foot_settings')
    for attr_name, rf, inv_rf, axis in settings:
        attr = attributes.add_attr(anim_null, attr_type='double', ln=attr_name)
        mc.connectAttr(attr, '{}.t{}'.format(rf, axis))
        mult = mc.createNode('multDoubleLinear', n='{}_mult'.format(inv_rf))
        mc.connectAttr(attr, '{}.input1'.format(mult))
        mc.setAttr('{}.input2'.format(mult), -1)
        mc.connectAttr('{}.output'.format(mult), '{}.t{}'.format(inv_rf, axis))
        attrs.append(attr)


def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise RuntimeError('Please provide items to set color of.')

    logging.debug('Setting auto color on {} items:'.format(len(items)))
    for item in items:
        logging.debug('{}- {}'.format(SPACE, item))

        logging.debug("{}Getting item's side...".format(SPACE * 2))
        side = get_item_side(item)
        logging.debug("{}side: '{}'".format(SPACE * 3, side))

        logging.debug("{}Getting corresponding color...".format(SPACE * 2))
        color = lib.COLORS.get(side, lib.DEFAULT_COLOR)
        logging.debug("{}Setting color: '{}'".format(SPACE * 3, color))
        display.set_color(item, color)


def add_to_display_layer(items, layer_name, color_index=None):
    if not mc.objExists(layer_name):
        layer = mc.createDisplayLayer(
            items, name=layer_name, number=1, empty=True)
        logging.debug('Created new display layer {}'.format(layer))
    layer_type = mc.objectType(layer_name)
    if layer_type != 'displayLayer':
        logging.warning('layer_name is of type: {}'.format(layer_type))
        raise RuntimeError('Given layer name is not a displayLayer')
    else:
        layer = layer_name

    mc.editDisplayLayerMembers(layer, items, noRecurse=True)
    if color_index:
        mc.setAttr('{}.color'.format(layer), color_index)
    return layer
