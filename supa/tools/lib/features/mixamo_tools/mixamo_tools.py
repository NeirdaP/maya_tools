import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import skin, hierarchy, attributes

# reload(skin)
# reload(hierarchy)
# reload(attributes)


CONNECT_MAPPING = {
    'c_root_anim': {
        'name': 'mixamorig:Hips'},
    'c_spine_1_anim': {
        'name': 'mixamorig:Spine', 'axes': ('z', 'x', 'y')},
    'c_spine_2_anim': {
        'name': 'mixamorig:Spine1', 'axes': ('z', 'x', 'y')},
    'c_spine_3_anim': {
        'name': 'mixamorig:Spine2', 'axes': ('z', 'x', 'y')},
    'c_neck_1_anim': {
        'name': 'mixamorig:Neck', 'axes': ('z', 'x', 'y')},
    'c_head_anim': {
        'name': 'mixamorig:Head', 'axes': ('z', 'x', 'y')},
    'c_head_tip_anim': {
        'name': 'mixamorig:HeadTop_End'},
    'l_clavicle_anim': {
        'name': 'mixamorig:LeftShoulder', 'axes': ('y', 'x', '-z')},
    'l_arm_1_fk_anim': {
        'name': 'mixamorig:LeftArm', 'axes': ('y', 'x', '-z')},
    'l_arm_2_fk_anim': {
        'name': 'mixamorig:LeftForeArm', 'axes': ('y', 'x', '-z')},
    'l_hand_fk_anim': {
        'name': 'mixamorig:LeftHand', 'axes': ('y', 'x', '-z')},
    'l_hand_ik_anim': {
        'name': 'mixamorig:LeftHand', 'axes': ('y', 'x', '-z')},
    'l_leg_1_fk_anim': {
        'name': 'mixamorig:LeftUpLeg', 'axes': ('z', 'x', 'y')},
    'l_leg_2_fk_anim': {
        'name': 'mixamorig:LeftLeg', 'axes': ('z', 'x', 'y')},
    'l_leg_3_fk_anim': {
        'name': 'mixamorig:LeftFoot', 'axes': ('z', 'x', 'y')},
    'l_foot_fk_anim': {
        'name': 'mixamorig:LeftFoot', 'axes': ('z', 'x', 'y')},
    'l_foot_ik_anim': {
        'name': 'mixamorig:LeftFoot', 'axes': ('z', 'x', 'y')},
    'l_toes_fk_anim': {
        'name': 'mixamorig:LeftToeBase', 'axes': ('z', 'y', 'x')},
    'l_toes_tip_fk_anim': {
        'name': 'mixamorig:LeftToe_End'},
    'l_fingerThumb_1_anim': {
        'name': 'mixamorig:LeftHandThumb1', 'axes': ('z', 'x', 'y')},
    'l_fingerThumb_2_anim': {
        'name': 'mixamorig:LeftHandThumb2', 'axes': ('z', 'x', 'y')},
    'l_fingerThumb_3_anim': {
        'name': 'mixamorig:LeftHandThumb3', 'axes': ('z', 'x', 'y')},
    'l_fingerThumb_tip_anim': {
        'name': 'mixamorig:LeftHandThumb4', 'axes': ('z', 'x', 'y')},
    'l_fingerIndex_1_anim': {
        'name': 'mixamorig:LeftHandIndex1', 'axes': ('z', 'x', 'y')},
    'l_fingerIndex_2_anim': {
        'name': 'mixamorig:LeftHandIndex2', 'axes': ('z', 'x', 'y')},
    'l_fingerIndex_3_anim': {
        'name': 'mixamorig:LeftHandIndex3', 'axes': ('z', 'x', 'y')},
    'l_fingerIndex_tip_anim': {
        'name': 'mixamorig:LeftHandIndex4', 'axes': ('z', 'x', 'y')},
    'l_fingerMiddle_1_anim': {
        'name': 'mixamorig:LeftHandMiddle1', 'axes': ('z', 'x', 'y')},
    'l_fingerMiddle_2_anim': {
        'name': 'mixamorig:LeftHandMiddle2', 'axes': ('z', 'x', 'y')},
    'l_fingerMiddle_3_anim': {
        'name': 'mixamorig:LeftHandMiddle3', 'axes': ('z', 'x', 'y')},
    'l_fingerMiddle_tip_anim': {
        'name': 'mixamorig:LeftHandMiddle4', 'axes': ('z', 'x', 'y')},
    'l_fingerRing_1_anim': {
        'name': 'mixamorig:LeftHandRing1', 'axes': ('z', 'x', 'y')},
    'l_fingerRing_2_anim': {
        'name': 'mixamorig:LeftHandRing2', 'axes': ('z', 'x', 'y')},
    'l_fingerRing_3_anim': {
        'name': 'mixamorig:LeftHandRing3', 'axes': ('z', 'x', 'y')},
    'l_fingerRing_tip_anim': {
        'name': 'mixamorig:LeftHandRing4', 'axes': ('z', 'x', 'y')},
    'l_fingerLittle_1_anim': {
        'name': 'mixamorig:LeftHandRing1', 'axes': ('z', 'x', 'y')},
    'l_fingerLittle_2_anim': {
        'name': 'mixamorig:LeftHandRing2', 'axes': ('z', 'x', 'y')},
    'l_fingerLittle_3_anim': {
        'name': 'mixamorig:LeftHandRing3', 'axes': ('z', 'x', 'y')},
    'l_fingerLittle_tip_anim': {
        'name': 'mixamorig:LeftHandRing4', 'axes': ('z', 'x', 'y')},
    'r_clavicle_anim': {
        'name': 'mixamorig:RightShoulder', 'axes': ('y', '-x', 'z')},
    'r_arm_1_fk_anim': {
        'name': 'mixamorig:RightArm', 'axes': ('y', '-x', 'z')},
    'r_arm_2_fk_anim': {
        'name': 'mixamorig:RightForeArm', 'axes': ('y', '-x', 'z')},
    'r_hand_fk_anim': {
        'name': 'mixamorig:RightHand', 'axes': ('-z', '-x', 'y')},
    'r_hand_ik_anim': {
        'name': 'mixamorig:RightHand', 'axes': ('-z', '-x', 'y')},
    'r_fingerThumb_1_anim': {
        'name': 'mixamorig:RightHandThumb1', 'axes': ('z', '-x', '-y')},
    'r_fingerThumb_2_anim': {
        'name': 'mixamorig:RightHandThumb2', 'axes': ('z', '-x', '-y')},
    'r_fingerThumb_3_anim': {
        'name': 'mixamorig:RightHandThumb3', 'axes': ('z', '-x', '-y')},
    'r_fingerThumb_tip_anim': {
        'name': 'mixamorig:RightHandThumb4', 'axes': ('z', '-x', '-y')},
    'r_fingerIndex_1_anim': {
        'name': 'mixamorig:RightHandIndex1', 'axes': ('z', '-x', '-y')},
    'r_fingerIndex_2_anim': {
        'name': 'mixamorig:RightHandIndex2', 'axes': ('z', '-x', '-y')},
    'r_fingerIndex_3_anim': {
        'name': 'mixamorig:RightHandIndex3', 'axes': ('z', '-x', '-y')},
    'r_fingerIndex_tip_anim': {
        'name': 'mixamorig:RightHandIndex4', 'axes': ('z', '-x', '-y')},
    'r_fingerMiddle_1_anim': {
        'name': 'mixamorig:RightHandMiddle1', 'axes': ('z', '-x', '-y')},
    'r_fingerMiddle_2_anim': {
        'name': 'mixamorig:RightHandMiddle2', 'axes': ('z', '-x', '-y')},
    'r_fingerMiddle_3_anim': {
        'name': 'mixamorig:RightHandMiddle3', 'axes': ('z', '-x', '-y')},
    'r_fingerMiddle_tip_anim': {
        'name': 'mixamorig:RightHandMiddle4', 'axes': ('z', '-x', '-y')},
    'r_fingerRing_1_anim': {
        'name': 'mixamorig:RightHandRing1', 'axes': ('z', '-x', '-y')},
    'r_fingerRing_2_anim': {
        'name': 'mixamorig:RightHandRing2', 'axes': ('z', '-x', '-y')},
    'r_fingerRing_3_anim': {
        'name': 'mixamorig:RightHandRing3', 'axes': ('z', '-x', '-y')},
    'r_fingerRing_tip_anim': {
        'name': 'mixamorig:RightHandRing4', 'axes': ('z', '-x', '-y')},
    'r_fingerLittle_1_anim': {
        'name': 'mixamorig:RightHandRing1', 'axes': ('z', '-x', '-y')},
    'r_fingerLittle_2_anim': {
        'name': 'mixamorig:RightHandRing2', 'axes': ('z', '-x', '-y')},
    'r_fingerLittle_3_anim': {
        'name': 'mixamorig:RightHandRing3', 'axes': ('z', '-x', '-y')},
    'r_fingerLittle_tip_anim': {
        'name': 'mixamorig:RightHandRing4', 'axes': ('z', '-x', '-y')},
    'r_leg_1_fk_anim': {
        'name': 'mixamorig:RightUpLeg', 'axes': ('z', '-x', '-y')},
    'r_leg_2_fk_anim': {
        'name': 'mixamorig:RightLeg', 'axes': ('z', '-x', '-y')},
    'r_leg_3_fk_anim': {
        'name': 'mixamorig:RightFoot', 'axes': ('z', '-x', '-y')},
    'r_foot_fk_anim': {
        'name': 'mixamorig:RightFoot', 'axes': ('z', '-x', '-y')},
    'r_foot_ik_anim': {
        'name': 'mixamorig:RightFoot', 'axes': ('z', '-x', '-y')},
    'r_toes_fk_anim': {
        'name': 'mixamorig:RightToeBase', 'axes': ('z', 'x', 'y')},
    'r_toes_tip_fk_anim': {
        'name': 'mixamorig:RightToe_End'},
}


SKELETON_MAPPING = {
    'mixamorig:Hips': 'c_root_jnt',
    'mixamorig:Spine': 'c_spine_1_jnt',
    'mixamorig:Spine1': 'c_spine_2_jnt',
    'mixamorig:Spine2': 'c_spine_3_jnt',
    'mixamorig:Neck': 'c_neck_jnt',
    'mixamorig:Head': 'c_head_jnt',
    'mixamorig:HeadTop_End': 'c_head_tip_jnt',
    'mixamorig:LeftShoulder': 'l_clavicle_jnt',
    'mixamorig:LeftArm': 'l_arm_1_jnt',
    'mixamorig:LeftForeArm': 'l_arm_2_jnt',
    'mixamorig:LeftHand': 'l_arm_3_jnt',
    'mixamorig:LeftHandThumb1': 'l_fingerThumb_1_jnt',
    'mixamorig:LeftHandThumb2': 'l_fingerThumb_2_jnt',
    'mixamorig:LeftHandThumb3': 'l_fingerThumb_3_jnt',
    'mixamorig:LeftHandThumb4': 'l_fingerThumb_tip_jnt',
    'mixamorig:LeftHandIndex1': 'l_fingerIndex_1_jnt',
    'mixamorig:LeftHandIndex2': 'l_fingerIndex_2_jnt',
    'mixamorig:LeftHandIndex3': 'l_fingerIndex_3_jnt',
    'mixamorig:LeftHandIndex4': 'l_fingerIndex_tip_jnt',
    'mixamorig:LeftHandMiddle1': 'l_fingerMiddle_1_jnt',
    'mixamorig:LeftHandMiddle2': 'l_fingerMiddle_2_jnt',
    'mixamorig:LeftHandMiddle3': 'l_fingerMiddle_3_jnt',
    'mixamorig:LeftHandMiddle4': 'l_fingerMiddle_tip_jnt',
    'mixamorig:LeftHandRing1': 'l_fingerRing_1_jnt',
    'mixamorig:LeftHandRing2': 'l_fingerRing_2_jnt',
    'mixamorig:LeftHandRing3': 'l_fingerRing_3_jnt',
    'mixamorig:LeftHandRing4': 'l_fingerRing_tip_jnt',
    'mixamorig:LeftHandPinky1': 'l_fingerLittle_1_jnt',
    'mixamorig:LeftHandPinky2': 'l_fingerLittle_2_jnt',
    'mixamorig:LeftHandPinky3': 'l_fingerLittle_3_jnt',
    'mixamorig:LeftHandPinky4': 'l_fingerLittle_tip_jnt',
    'mixamorig:RightShoulder': 'r_clavicle_jnt',
    'mixamorig:RightArm': 'r_arm_1_jnt',
    'mixamorig:RightForeArm': 'r_arm_2_jnt',
    'mixamorig:RightHand': 'r_arm_3_jnt',
    'mixamorig:RightHandThumb1': 'r_fingerThumb_1_jnt',
    'mixamorig:RightHandThumb2': 'r_fingerThumb_2_jnt',
    'mixamorig:RightHandThumb3': 'r_fingerThumb_3_jnt',
    'mixamorig:RightHandThumb4': 'r_fingerThumb_tip_jnt',
    'mixamorig:RightHandIndex1': 'r_fingerIndex_1_jnt',
    'mixamorig:RightHandIndex2': 'r_fingerIndex_2_jnt',
    'mixamorig:RightHandIndex3': 'r_fingerIndex_3_jnt',
    'mixamorig:RightHandIndex4': 'r_fingerIndex_tip_jnt',
    'mixamorig:RightHandMiddle1': 'r_fingerMiddle_1_jnt',
    'mixamorig:RightHandMiddle2': 'r_fingerMiddle_2_jnt',
    'mixamorig:RightHandMiddle3': 'r_fingerMiddle_3_jnt',
    'mixamorig:RightHandMiddle4': 'r_fingerMiddle_tip_jnt',
    'mixamorig:RightHandRing1': 'r_fingerRing_1_jnt',
    'mixamorig:RightHandRing2': 'r_fingerRing_2_jnt',
    'mixamorig:RightHandRing3': 'r_fingerRing_3_jnt',
    'mixamorig:RightHandRing4': 'r_fingerRing_tip_jnt',
    'mixamorig:RightHandPinky1': 'r_fingerLittle_1_jnt',
    'mixamorig:RightHandPinky2': 'r_fingerLittle_2_jnt',
    'mixamorig:RightHandPinky3': 'r_fingerLittle_3_jnt',
    'mixamorig:RightHandPinky4': 'r_fingerLittle_tip_jnt',
    'mixamorig:LeftUpLeg': 'l_leg_1_jnt',
    'mixamorig:LeftLeg': 'l_leg_2_jnt',
    'mixamorig:LeftFoot': 'l_foot_jnt',
    'mixamorig:LeftToeBase': 'l_toes_jnt',
    'mixamorig:LeftToe_End': 'l_toes_tip_jnt',
    'mixamorig:RightUpLeg': 'r_leg_1_jnt',
    'mixamorig:RightLeg': 'r_leg_2_jnt',
    'mixamorig:RightFoot': 'r_foot_jnt',
    'mixamorig:RightToeBase': 'r_toes_jnt',
    'mixamorig:RightToe_End': 'r_toes_tip_jnt',
}

SPACE = ' ' * 4
ORIGIN_MTX = [
    1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0,
    1.0]

CONNECT_MODES = ('Constraints', 'Connections')


def set_bind_pose(
        mesh, root_joint='mixamorig:Hips', rest_frame=0, bind_pose_frame=-5):
    '''
    Function that guesses and sets a mixamo skeletton to its original bind pose
    '''
    logger = logging.getLogger('set_bind_pose')
    logger.setLevel(logging.DEBUG)
    relatives = maya.cmds.listRelatives(root_joint, ad=True)
    for item in relatives:
        for time in (rest_frame, bind_pose_frame):
            for axis in ('x', 'y', 'z'):
                attribute = '{}.r{}'.format(item, axis)
                value = maya.cmds.getAttr(attribute)
                if time:
                    value = 0
                logger.debug(
                    "Setting keyframe value '{}' on attribute '{}', at frame "
                    "{}".format(value, attribute, time))
                maya.cmds.setKeyframe(
                    item,
                    attribute='r{}'.format(axis),
                    time=time,
                    value=value)

    maya.cmds.currentTime(bind_pose_frame)
    min_frame = min([bind_pose_frame, rest_frame])
    max_frame = max([bind_pose_frame, rest_frame])
    if min_frame < maya.cmds.playbackOptions(query=True, minTime=True):
        maya.cmds.playbackOptions(minTime=min_frame)
    if max_frame > maya.cmds.playbackOptions(query=True, maxTime=True):
        maya.cmds.playbackOptions(minTime=max_frame)

    # Place root_joint at the World's origin
    maya.cmds.xform(root_joint, ws=True, matrix=ORIGIN_MTX)

    # Calculate root offset ###################################################
    v0 = ('{}.vtx[0]'.format(mesh))

    # Get Source position -----------------------------------------------------
    v0_src_pos = maya.cmds.xform(v0, query=True, ws=True, t=True)
    root_src_pos = maya.cmds.xform(root_joint, query=True, ws=True, t=True)

    # Disable skinCluster
    skin_clusters = skin.get_relatedSkinClusters(mesh)
    if not skin_clusters:
        raise RuntimeError('Given mesh has no skin_cluster'.format())

    skin_cluster = skin_clusters[0]
    envelope_attr = '{}.envelope'.format(skin_cluster)
    maya.cmds.setAttr(envelope_attr, 0)

    # Get Destination position ------------------------------------------------
    v0_dest_pos = maya.cmds.xform(v0, query=True, ws=True, t=True)

    v0_offset = [
        v0_dest_pos[0] - v0_src_pos[0],
        v0_dest_pos[1] - v0_src_pos[1],
        v0_dest_pos[2] - v0_src_pos[2],
    ]
    logger.debug('Calculated v0_offset: {}'.format(v0_offset))

    root_dest_pos = [
        root_src_pos[0] + v0_offset[0],
        root_src_pos[1] + v0_offset[1],
        root_src_pos[2] + v0_offset[2],
    ]
    logger.debug('root_dest_pos: {}'.format(root_dest_pos))

    ###########################################################################

    # Offsetting root_joint to match mesh's bind pose
    maya.cmds.xform(root_joint, ws=True, t=root_dest_pos)

    logger.debug("Restore SkinCluster's enveloppe")
    maya.cmds.setAttr(envelope_attr, 1)

    return True


def connect_mixamo(
        anim_pattern='*_anim', switch_pattern='*switch_anim', mode=0):
    '''
    Function that connects a mixamo skeletton as an input of an fully built
    automonk rig
    '''

    logger = logging.getLogger('connect_mixamo')
    logger.setLevel(logging.DEBUG)
    print('mode: {}'.format(mode))

    # Get automonk items
    automonk_items = maya.cmds.ls(anim_pattern)
    automonk_switches = maya.cmds.ls(switch_pattern)

    if not automonk_items:
        message = (
            "Unable to find any automonk_item from pattern ('{}') in the "
            "current scene.\nPlease make sure that an automonk setup has been "
            "imported first.".format(anim_pattern))
        logger.error(message)
        return message

    logger.debug('automonk_items:')
    for item in automonk_items:
        logger.debug('{}- {}'.format(SPACE, item))
        if item in CONNECT_MAPPING:
            mixamo_item_dict = CONNECT_MAPPING.get(item)

            mixamo_item = mixamo_item_dict.get('name', None)
            default_axes = ('x', 'y', 'z')
            mixamo_item_axes = mixamo_item_dict.get('axes', default_axes)
            if mixamo_item:
                logger.debug(
                    '{}mixamo_item: {}'.format(SPACE * 2, mixamo_item))
                item_parent = maya.cmds.listRelatives(item, parent=True)[0]
                logger.debug(
                    '{}item_parent: {}'.format(SPACE * 3, item_parent))

                target = item
                if mode == 0:
                    logger.debug(
                        '{}Applying orientConstraint {} {}'.format(
                            SPACE * 3, mixamo_item, target))
                    try:
                        maya.cmds.orientConstraint(
                            mixamo_item, target, mo=True)
                    except Exception:
                        logger.info('orientConstraint Failed')

                    logger.debug(
                        '{}Applying pointConstraint {} {}'.format(
                            SPACE * 3, mixamo_item, target))
                    try:
                        maya.cmds.pointConstraint(mixamo_item, target, mo=True)
                    except Exception:
                        logger.info('pointConstraint Failed')
                elif mode > 0:
                    logger.debug('{}Using Connections mode'.format(SPACE * 3))
                    logger.debug(
                        '{}looking for leg_3_fk {}'.format(
                            SPACE * 3, item))
                    if 'leg_3_fk' in item:
                        logger.info('Ignoring {}'.format(mixamo_item))
                        continue
                    for channel in ('r', 's'):
                        logger.debug('default_axes: {}'.format(default_axes))
                        logger.debug(
                            'mixamo_item_axes: {}'.format(mixamo_item_axes))
                        for s_axis, t_axis in zip(
                                default_axes, mixamo_item_axes):
                            tgt_attr = (
                                '{}.{}{}'.format(target, channel, t_axis))
                            if '-' in t_axis:
                                logger.debug(
                                    '{}t_axis: {}'.format(SPACE, t_axis))
                                t_axis = t_axis[1:]
                                logger.debug(
                                    '{}t_axis: {}'.format(SPACE, t_axis))
                                tgt_attr = (
                                    '{}.{}{}'.format(target, channel, t_axis))
                                if channel == 'r':
                                    neg_mult_name = (
                                        '_'.join(
                                            (
                                                target, channel, t_axis, 'neg',
                                                'mult')))
                                    neg_mult = maya.cmds.createNode(
                                        'multDoubleLinear', n=neg_mult_name)

                                    maya.cmds.setAttr(
                                        '{}.input2'.format(neg_mult), -1)
                                    maya.cmds.connectAttr(
                                        '{}.output'.format(neg_mult), tgt_attr)
                                    tgt_attr = ('{}.input1'.format(neg_mult))
                            src_attr = (
                                '{}.{}{}'.format(mixamo_item, channel, s_axis))
                            maya.cmds.connectAttr(src_attr, tgt_attr)
                    if mixamo_item == 'mixamorig:Hips':
                        maya.cmds.pointConstraint(mixamo_item, target, mo=True)
            if item in automonk_switches:
                logger.debug(
                    "{}item '{}' is  a switch and will be set to fk mode"
                    .format(SPACE * 2, item))
                maya.cmds.setAttr('{}.ik'.format(item), 0)


def convert_skeleton(root_joint='mixamorig:Hips'):
    '''
    # Function that creates a duplicate skeleton compatible with the automonk
    # from a generic mixamo generated skeleton.
    '''
    logger = logging.getLogger('convert_skeleton')
    logger.setLevel(logging.DEBUG)
    relatives = hierarchy.get_full_hierarchy(root_joint)
    logger.debug('relatives:')

    am_skeleton = []
    for item in relatives:
        logger.debug('{}- {}'.format(SPACE, item))
        # Get automonk name
        am_name = SKELETON_MAPPING.get(item, None)
        if not am_name:
            logger.warning(
                "{}Unrecognized item '{}' will be ignored".format(
                    SPACE * 2, item))
            continue

        # Get Item Parent
        item_parents = maya.cmds.listRelatives(item, parent=True)
        am_parent = None
        if item_parents:
            item_parent = item_parents[0]
            am_parent = SKELETON_MAPPING.get(item_parent)

        # Duplicate item
        logger.debug(
            "{}Duplicating item with name '{}'...".format(SPACE * 2, am_name))
        am_item = maya.cmds.duplicate(item, po=True, name=am_name)[0]

        if am_parent:
            am_item = maya.cmds.parent(am_item, am_parent)[0]
        am_skeleton.append(am_item)

    # Add missing elements
    template_jnt_grp = maya.cmds.createNode(
        'transform', name='template_jnt_grp')
    maya.cmds.parent(am_skeleton[0], template_jnt_grp)
    for am_item in am_skeleton:
        radius = maya.cmds.getAttr('{}.radius'.format(am_item))
        attributes.add_attr(am_item, 'double', 'animRadius', dv=radius)
        maya.cmds.setAttr('{}.animRadius'.format(am_item), radius)
