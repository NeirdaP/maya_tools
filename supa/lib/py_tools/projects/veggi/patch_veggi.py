import os

import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER
import maya.cmds
import maya.mel
from smks_core.pipe import tools
from smks_core.rigging import squash
from smks_core.utils.maya import attributes
from smks_core.utils.maya import deformers
from smks_core.utils.maya import skinning
from supa.lib.py_tools.projects.veggi import veggiHairControl
from smks_core.rigging import rivet
from smks_core.rigging import connections

# reload(tools)
# reload(squash)
# reload(attributes)
# reload(deformers)
# reload(skin)
# reload(rivet)
# reload(veggiHairControl)


SIDES = ('l', 'r')


def patch_neck():
    maya.cmds.parent('c_head_anim_jnt_null', 'c_neck_1_anim')
    maya.cmds.parent('c_c_neck_2_anim_parent_grp', 'c_neck_1_anim')
    maya.cmds.parent('c_neck_2_anim_jnt_null', 'c_head_anim')


def patch_spine():
    settings = (
        ('j1ScaleBlend', .1),
        ('j2ScaleBlend', .8),
        ('j3ScaleBlend', 1),
        ('j4ScaleBlend', .8),
        ('j5ScaleBlend', .1),
    )
    for attr, value in settings:
        maya.cmds.setAttr('c_spine_ribbon1_system_grp.{}'.format(attr), value)


def patch_clavicles_controllers():
    clavicle_points = maya.cmds.ls(
        'l_clavicle_animShape1.cv[2:3]',
        'l_clavicle_animShape1.cv[6:7]',
        'l_clavicle_animShape1.cv[12:15]',
        'r_clavicle_animShape1.cv[0:1]',
        'r_clavicle_animShape1.cv[4:5]',
        'r_clavicle_animShape1.cv[8:11]')
    maya.cmds.scale(1, 1, 0, clavicle_points, r=True)


def patch_ik_feet_controllers():
    '''
    IN: select -r l_foot_ik_animShape1.cv[1:2] l_foot_ik_animShape1.cv[7:8]
        l_foot_ik_animShape1.cv[10:13] ;
    OUT: select -r l_foot_ik_animShape1.cv[0] l_foot_ik_animShape1.cv[3:6]
        l_foot_ik_animShape1.cv[9] l_foot_ik_animShape1.cv[14:15]
    '''
    cvs = (
        ('l', 'In', (1, 2, 7, 8, 10, 11, 12, 13)),
        ('l', 'Out', (0, 3, 4, 5, 6, 9, 14, 15)),
        ('r', 'In', (0, 3, 4, 5, 6, 9, 14, 15)),
        ('r', 'Out', (1, 2, 7, 8, 10, 11, 12, 13)),
        ('l', 'Tip', (0, 1, 4, 5, 8, 9, 10, 11)),
        ('l', 'Heel', (2, 3, 6, 7, 12, 13, 14, 15)),
        ('r', 'Tip', (2, 3, 6, 7, 12, 13, 14, 15)),
        ('r', 'Heel', (0, 1, 4, 5, 8, 9, 10, 11)),
    )
    for side, direction, indexes in cvs:
        joint = '{}_foot_rf{}_jnt'.format(side, direction)
        joint_position = maya.cmds.xform(joint, q=True, ws=True, t=True)
        for index in indexes:
            cv = '{}_foot_ik_animShape1.cv[{}]'.format(side, index)
            cv_position = maya.cmds.xform(cv, q=True, ws=True, t=True)
            position = (0, 0, 0)
            if direction in ('In', 'Out'):
                position = (joint_position[0], cv_position[1], cv_position[2])
            elif direction in ('Tip', 'Heel'):
                position = (cv_position[0], cv_position[1], joint_position[2])

            print("Setting cv '{}' to position {}, {}, {}".format(
                cv, position[0], position[1], position[2]))
            maya.cmds.xform(
                cv, ws=True,
                t=(position[0], position[1], position[2]))


def patch_hair_controllers():
    maya.mel.eval('amSrc(amPath()+"amReplaceShape.mel");')
    hair_pattern = '?_hair?_?_anim'
    print("hair_pattern: {}".format(hair_pattern))

    items = maya.cmds.ls(hair_pattern)
    for item in items:
        maya.mel.eval(
            'amReplaceShapeFromType("circle", <<1,0,0>>, {"%s"})' % (item))


def patch_controllers_shape():
    patch_hair_controllers()
    patch_clavicles_controllers()
    if maya.cmds.objExists('l_foot_ik_anim'):
        patch_ik_feet_controllers()


def patch_set_character(character):
    # Frutti Exception (since he is identical to Veggi)
    if character == 'Frutti':
        maya.cmds.rename('veggi_set', '{}_set'.format(character))

    print("Setting character '{}'...".format(character))

    # Patch msh_grp
    msh_grp = 'msh_grp'

    # Update
    maya.cmds.setAttr(
        '{}.vrayUserAttributes'.format(msh_grp), '{}=sel'.format(character),
        type='string')

    # Patch BKSN
    base_bksn = 'Veggi_BKSN'
    if maya.cmds.objExists(base_bksn):
        maya.cmds.rename(base_bksn, '{}_BKSN'.format(character))


def patch_color(character):
    '''
    "eyebrows_lambert.color"  0.55555 0.0793622 0.114321
    "eyebrows_lambert.ambientColor"  0.316243 0.00807202 0.0214389
    '''
    if 'Frutti' in character:
        character = 'Frutti'
    character_low = character.lower()
    print("Setting colors for character '{}'...".format(character))
    for part in ('skin', 'eyebrows', 'eyelashes', 'iris', 'pupil', 'tongue'):
        if part != 'tongue' and character != 'Frutti':
            # Get character part Color
            source_shader = '_'.join((character_low, part, 'lambert'))
            print("source_shader: {}".format(source_shader))
            color = maya.cmds.getAttr('{}.color'.format(source_shader))[0]
            print('color: {}'.format(color))
            ambient_color = maya.cmds.getAttr(
                '{}.ambientColor'.format(source_shader))[0]
            print('ambient_color: {}'.format(ambient_color))
            # Apply character part Color
            destination_shader = '_'.join((part, 'lambert'))
            maya.cmds.setAttr(
                '{}.color'.format(destination_shader),
                color[0], color[1], color[2])
            maya.cmds.setAttr(
                '{}.ambientColor'.format(destination_shader),
                ambient_color[0], ambient_color[1], ambient_color[2])

    maya.cmds.setAttr('eyeball_lambert.ambientColor', 0.4, 0.4, 0.4)
    maya.cmds.setAttr('specular_lambert.ambientColor', 1, 1, 1)
    maya.cmds.setAttr('cornea_blinn.eccentricity', 0)


def patch_cloud():
    geometry = 'cloud_msh'
    controller = 'c_pelvis_anim'
    maya.cmds.skinCluster('c_pelvis_skin', geometry, toSelectedBones=True)
    geometry = 'cloud_msh'
    controller = 'c_pelvis_anim'
    name = 'cloud_wave'
    wave_handle = deformers.add_wave_deformer(
        geometry, name=name, controller=controller,
        remove_list=['cloud'])
    maya.cmds.parent(wave_handle, controller)
    presets = (
        ('wave_amplitude', 0.01),
        ('wave_wavelength', 1.5),
    )
    for attr, value in presets:
        maya.cmds.setAttr('.'.join((controller, attr)), value)


def patch_shoulder_twist(side):
    # Fix shoulder twist
    first_ribbon_null = '{}_arm_ribbon1_first_anim_null'.format(side)
    clavicle_anim = '{}_clavicle_anim'.format(side)
    arm1_jnt = '{}_arm_1_ribbonJnt'.format(side)
    arm2_jnt = '{}_arm_2_ribbonJnt'.format(side)
    maya.cmds.delete(
        '{}_parentConstraint1'.format(first_ribbon_null))

    up_null = maya.cmds.duplicate(
        first_ribbon_null, po=True, n='{}_arm_fix_up_null'.format(side))[0]
    sign = 1
    if side == 'r':
        sign = -1
    value = 15 * sign
    # maya.cmds.setAttr('{}.ty'.format(up_null), value)
    maya.cmds.move(0, 0, value, up_null, r=True, os=True, wd=True,)
    maya.cmds.parent(up_null, clavicle_anim)
    maya.cmds.aimConstraint(
        arm2_jnt, first_ribbon_null, aimVector=(sign, 0, 0),
        upVector=(0, 0, sign), worldUpType="object", worldUpObject=up_null)
    maya.cmds.pointConstraint(arm1_jnt, first_ribbon_null)


def patch_eyelashes(side, body_msh='body_msh'):
    msh = '{}_eyelash_msh'.format(side)
    skin_proxy = '{}_eyelash_skinProxy'.format(side)
    maya.cmds.select(skin_proxy, body_msh, replace=True)
    maya.cmds.CreateWrap()

    maya.cmds.select(msh, skin_proxy, replace=True)
    maya.cmds.CreateWrap()


def patch_eye(side, character):
    # Parent eyes msh grps to msh_grp
    maya.cmds.parent('{}_eye_msh_grp'.format(side), 'head_msh_grp')

    # Set Iris/Pupil default values
    eye_anim = '{}_eye_anim'.format(side)
    value = 5.3
    if character == 'Angry':
        value = 4.5

    settings = [
        ('irisOutSizeOffset', 0.56),
        ('irisRadius', 3),
        ('pupilRadius', value),
        ('irisInDepth', -0.35),
    ]

    if character != 'Angry':
        settings.append(('specularHOffset', 1.61))

    for attr, default_value in settings:
        attribute = '.'.join((eye_anim, attr))
        maya.cmds.setAttr(attribute, default_value)
        attributes.set_default_value(attribute, default_value)

    # Set Iris/Pupil default values
    eye_position = maya.cmds.xform(
        '{}_eye_offset_anim_null'.format(side), q=True, ws=True, t=True)
    print('{} eye_position: {}'.format(side, eye_position))


def patch_eye_offset(side):
    facial_eye_jnt = 'facial:{}_eye_jnt'.format(side)
    offset_jnt_name = '{}_eye_offset_jnt'.format(side)
    offset_jnt_null_name = '{}_eye_offset_jnt_null'.format(side)
    eye_aim_system_grp = '{}_eye_aim_system_grp'.format(side)
    eye_aim_offset_null = '{}_eye_aim_offset_null'.format(side)

    offset_jnt = maya.cmds.duplicate(
        facial_eye_jnt, po=True, n=offset_jnt_name)[0]
    maya.cmds.xform(offset_jnt, ws=True, t=(0, 0, 0))
    maya.cmds.parent(offset_jnt, eye_aim_system_grp, a=True)
    offset_jnt_null = maya.cmds.duplicate(
        offset_jnt, po=True, n=offset_jnt_null_name)[0]
    maya.cmds.parent(offset_jnt, offset_jnt_null)
    if side == 'r':
        maya.cmds.setAttr('.'.join((offset_jnt_null, 'scaleX')), -1)
    maya.cmds.parent(eye_aim_offset_null, offset_jnt)

    for channel in ('t', 'r', 's'):
        src = 'facial:{}_eye_globalCtrl_anim'.format(side)
        dest = offset_jnt
        print('src: {}'.format(src))
        print('dest: {}'.format(dest))
        connections.connect_attributes(
            ['.'.join((src, channel))], ['.'.join((dest, channel))])


def patch_arm(side):
    maya.cmds.setAttr('{}_arm_switch_anim.ik'.format(side), 0)

    # Reparent Arm3 underneath Hand
    hand_null = '{}_hand_fk_anim_null'.format(side)
    arm2_anim = '{}_arm_2_fk_anim'.format(side)
    arm3_null = '{}_arm_3_fk_anim_null'.format(side)
    arm3_anim = '{}_arm_3_fk_anim'.format(side)
    hand_anim = '{}_hand_fk_anim'.format(side)

    maya.cmds.parent(hand_null, arm2_anim)
    maya.cmds.parent(arm3_null, hand_anim)
    for item in (arm3_null, arm3_anim):
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                maya.cmds.setAttr(
                    '{}.{}{}'.format(item, channel, axis), lock=True)
        maya.cmds.setAttr('{}.v'.format(item), 0, lock=True)

    # Patch shoulders Average System
    avg_system_grp_attr = '{}_arm_avg_system_grp.rotation_factorY'.format(side)
    maya.cmds.setAttr(avg_system_grp_attr, 0.0)

    for direction, value in (('min', -57.057434732), ('max', 63.786636701)):
        avg_attr = '{}_arm_{}_rotation_line.ry'.format(side, direction)
        maya.cmds.setAttr(avg_attr, value)

    patch_shoulder_twist(side)


def patch_hair(character):
    if character in ('Veggi', 'Angry'):
        # Patch Hair Control with Marine Script
        veggiHairControl.hair_control()


def patch_spine_ribbon():
    master_attr = 'c_spine_1_anim.amRibbon'
    constraints = (
        'c_spine_ribbon1_mid_anim_null_parentConstraint1',
        'c_spine_ribbon1_last_anim_null_parentConstraint1',
    )
    attrs = (
        'c_spine_2_ribbonJntW0',
        'c_spine_3_skin_avg1_null1W0',
    )
    for constraint, attr in zip(constraints, attrs):
        slave_attr = '.'.join((constraint, attr))
        maya.cmds.connectAttr(master_attr, slave_attr)


def patch_arms_blendshape(character):
    # Import blendshapes
    bs_path = os.path.join(
        'P:', os.path.sep, 'KABARET_PROJECTS', 'FruttiVeggi', 'AWAY', 'Users',
        'simonreynaud', character, 'bs', 'shoulder_bs_grp.ma')
    maya.cmds.file(bs_path, i=True)

    body_parts = (
        ('body', ('l_shoulder_bs', 'r_shoulder_bs', 'l_hip_bs')),
        ('tshirt', ('l_tshirt_bs', 'r_tshirt_bs')),
    )
    for part, bs_patterns in body_parts:
        # Create bs_node
        bs_node_name = '_'.join((part, 'bsNode'))
        base_msh = '_'.join((part, 'msh'))
        blendshapes = maya.cmds.ls(bs_patterns, sn=True)
        if blendshapes and maya.cmds.objExists(base_msh):
            bs_node = maya.cmds.blendShape(
                blendshapes, base_msh, foc=True, n=bs_node_name)[0]
            print(('bs_node: {}'.format(bs_node)))

            # Get weights list from bs_node
            weights = maya.cmds.listAttr(bs_node, m=True, st='weight')

            for weight in weights:
                # Get Side
                side = weight.split('_')[0]
                print(('side: {}'.format(side)))

                # Add custom attr 'l_arm_switch_anim.ShoulderBS'
                if weight == 'l_hip_bs':
                    switch_anim = 'l_leg_switch_anim'
                    attr_name = 'HipBS'
                else:
                    switch_anim = '{}_arm_switch_anim'.format(side)
                    attr_name = 'ShoulderBS'

                bs_attr_name = '.'.join((switch_anim, attr_name))
                if not maya.cmds.objExists(bs_attr_name):
                    print('Adding attr {} ...'.format(bs_attr_name))
                    bs_attr = smks_core.utils.maya.attributes.add.add_attr(
                        switch_anim, 'double', attr_name, min_value=0.0,
                        max_value=2)
                else:
                    print(('attr {} already exists.'.format(bs_attr_name)))
                    bs_attr = str(bs_attr_name)
                print(('bs_attr: {}'.format(bs_attr)))

                bs_node_attr = '.'.join((bs_node, weight))
                print(('bs_node_attr: {}'.format(bs_node_attr)))

                print(('Connecting {} -> {} ...'.format(bs_attr, bs_node_attr)))
                maya.cmds.connectAttr(bs_attr, bs_node_attr)

    maya.cmds.parent('shoulder_bs_grp', 'setup_grp')


def patch_restore_skin(character):
    body_parts = ('body', 'hair', 'shoes')

    maya.mel.eval('amSrc(amPath()+"amSkinObject.mel");')

    for part in body_parts:
        # Import latest skin backup file
        file_name = '{}_skin.ma'.format(part)
        stored_skin_path = os.path.join(
            'P:', os.path.sep, 'KABARET_PROJECTS', 'FruttiVeggi', 'AWAY',
            'Users', 'simonreynaud', character, 'skin')
        stored_skin_file_path = os.path.join(stored_skin_path, file_name)
        namespace = 'skin'
        print('looking for file at: {}'.format(stored_skin_file_path))
        if os.path.isfile(stored_skin_file_path):
            maya.cmds.file(stored_skin_file_path, i=True, namespace=namespace)
            # geometry = '_'.join((character_low, part, 'msh'))
            geometry = '_'.join((part, 'msh'))

            patterns = []
            proxy_namespace = None
            if part == 'body':
                patterns = [
                    '?_brow_msh',
                    '?_eye_ffdLattice',
                    '?_eyelashes_msh',
                    'tshirt_msh',
                    'pants_msh',
                    'glasses_msh',
                    'angry_A_*_msh',
                    'beret_msh',
                ]
            elif part == 'shoes':
                # Import shoe proxy
                proxy_namespace = 'proxy'
                proxy_file_name = '{}_{}.ma'.format(part, proxy_namespace)
                stored_skin_file_path = os.path.join(
                    stored_skin_path, proxy_file_name)
                print('looking for file at: {}'.format(stored_skin_file_path))
                maya.cmds.file(
                    stored_skin_file_path, i=True, namespace=proxy_namespace)
                namespace_content = maya.cmds.namespaceInfo(
                    proxy_namespace, listNamespace=True)
                geometries = maya.cmds.ls(namespace_content, et='transform')
                if not geometries:
                    RuntimeError('No proxy found!')
                if len(geometries) == 1:
                    geometry = geometries[0]
                else:
                    RuntimeError(
                        'Too much proxies found! ({})'.format(len(geometries)))
                patterns = [
                    '?_fabric_parts_0?_msh',
                    '?_lace_??_msh',
                    '?_metal_parts_ring_??_msh',
                    '?_toes_parts_msh',
                    '?_sole_msh',
                ]
            elif part == 'hair':
                geometry = 'hair_msh'
                # patterns = ['hair_msh',]

            # Restore skin on body_msh from latest skin backup
            namespace_content = maya.cmds.namespaceInfo(
                namespace, listNamespace=True)
            skin_backup = maya.cmds.ls(namespace_content, et='transform')

            print((
                "Restoring skin on geometry '{}' from skin_backup '{}'"
                .format(geometry, skin_backup)))
            skinning.restore_skin(geometry, skin_backup)

            # Delete imported skin backup
            maya.cmds.namespace(
                removeNamespace=namespace, deleteNamespaceContent=True)

            # Copy Skin patterns
            if patterns:
                for pattern in patterns:
                    items = maya.cmds.ls(pattern)
                    if items:
                        for item in items:
                            maya.mel.eval(
                                'amCopySkin("%s", {"%s"})' % (geometry, item))

    # Copy skin tongue
    skin_source = 'c_tongue_ribbon1_skin_proxy'
    tongue_msh = 'tongue_msh'
    maya.mel.eval('amCopySkin("%s", {"%s"})' % (skin_source, tongue_msh))

    if proxy_namespace:
        maya.cmds.namespace(
            removeNamespace=proxy_namespace, deleteNamespaceContent=True)


def patch_rename_body(character):
    # Rename veggi_body_msh into body_msh
    character_low = character.lower()
    body_msh_name = '{}_body_msh'.format(character_low)
    print('looking for {}...'.format(body_msh_name))
    if maya.cmds.objExists(body_msh_name):
        maya.cmds.rename(body_msh_name, 'body_msh')
    else:
        maya.cmds.rename('veggi_body_msh', 'body_msh')


def patch_import_facial(character):
    # Import Facial
    maya.mel.eval('amSrc(amPath()+"amFacialRig.mel");')
    file_path = '/'.join(
        (
            'P:', 'KABARET_PROJECTS', 'FruttiVeggi', 'WORK', 'banks', 'Bank',
            'CHARS', 'Veggi', 'facial', 'VALID=Veggi_facial.ma'))
    print('file_path: {}'.format(file_path))
    maya.mel.eval('amFacialRigImport("{}", 1)'.format(file_path))

    # Clean display
    anim_grps = maya.cmds.ls('facial:*_*ANIM_GRP')
    for anim_grp in anim_grps:
        maya.cmds.setAttr('.'.join((anim_grp, 'v')), 0)

    # Clean outliner
    maya.cmds.parent('facial:Veggi_facial_grp', 'setup_grp')

    # Set Eyelids Default Values
    for side in SIDES:
        for part, value in (('High', 6), ('Low', -6)):
            attribute = 'facial:{}_lid{}_mid_anim.ty'.format(side, part)
            maya.cmds.setAttr(attribute, value)
            # attributes.set_default_value(attribute, value)

    # Set Angry Mode to 0
    if character == 'Angry':
        maya.cmds.setAttr('facial:ctrl_anim.SwitchAngry', 1)
    else:
        maya.cmds.setAttr('facial:ctrl_anim.SwitchAngry', 0)

    maya.cmds.reorderDeformers(
        'facial:body_msh_bsNode', 'body_bsNode', 'body_msh')


def patch_teeth():
    for part, edge1, edge2 in (('High', 400, 2894), ('Low', 216, 2712)):
        teeth_anim_null = 'c_teeth{}_anim_null'.format(part)
        edge1_name = 'body_msh.e[{}]'.format(edge1)
        edge2_name = 'body_msh.e[{}]'.format(edge2)
        rivet_name = 'c_teeth{}_rivet'.format(part)
        tongue_jnt_null = 'c_tongue_1_anim_jnt_null'
        teeth_rivet = rivet.create((edge1_name, edge2_name), rivet_name)
        maya.cmds.parent(teeth_rivet, 'anim_grp')
        for axis in ('X', 'Y', 'Z'):
            maya.cmds.setAttr(
                '{}Shape.localScale{}'.format(teeth_rivet, axis), 0)
        print(teeth_rivet)

        # duplicate = maya.cmds.duplicate(teeth_anim_null, po=True)[0]
        # maya.cmds.parent(teeth_anim_null, teeth_rivet)
        # maya.cmds.scaleConstraint(duplicate, teeth_anim_null)
        maya.cmds.parentConstraint(teeth_rivet, teeth_anim_null, mo=True)
        if part == 'Low':
            # duplicate = maya.cmds.duplicate(tongue_jnt_null, po=True)[0]
            # maya.cmds.parent(tongue_jnt_null, teeth_rivet)
            # maya.cmds.scaleConstraint(duplicate, tongue_jnt_null)
            maya.cmds.parentConstraint(teeth_rivet, tongue_jnt_null, mo=True)

        # # Scale Teeth controller shape
        # maya.cmds.scale(
        #     0.318464, 1, 1, 'c_teeth{}_anim.cv[*]'.format(part), r=True)

    maya.cmds.setAttr('facial:bs_lowTeeth_RESULT.lowTeeth_BS_msh', 0)


def patch_clean_display():
    anim_joints = maya.cmds.listRelatives(
        'anim_grp', ad=True, typ='joint')
    for joint in anim_joints:
        maya.cmds.setAttr('{}.drawStyle'.format(joint), 2)
        maya.cmds.setAttr("{}.displayLocalAxis".format(joint), 0)

    items_to_hide = ('setup_grp', )
    for item_to_hide in items_to_hide:
        maya.cmds.setAttr('{}.v'.format(item_to_hide), 0)

    msh_grp = 'msh_grp'

    # Delete empty msh_grp (not necessary if objects were imported
    # from the mod reference before generating rig)
    if not maya.cmds.listRelatives(msh_grp):
        maya.cmds.delete(msh_grp)

    # Delete useless mod groups
    useless_groups = (
        'body_pieces_geo_grp',
        'full_body_geo_grp',
        'eyes_geo_grp',
    )
    for group in useless_groups:
        print('deleting {}...'.format(group))
        maya.cmds.delete(group)


def patch_delete_useless_meshes(character):
    character_low = character.lower()
    # Delete other character meshes
    character_set = '{}_set'.format(character_low)
    useless_meshes = maya.cmds.sets(character_set, q=True)
    maya.cmds.delete(useless_meshes)


def get_character():
    # Get Asset Name (Ignore whatever version that may stand before the name)
    character = tools.get_scene_info('asset').split('=')[-1]
    return character


def patch_veggi():
    maya.cmds.undoInfo(openChunk=True)
    logger = LOGGER.getLogger('patch_veggi')

    character = get_character()
    print(character)

    # Patch Neck
    patch_neck()

    # Patch Spine
    patch_spine()

    # Patch controllers shape
    patch_controllers_shape()

    # Patch Spine attribute
    patch_spine_ribbon()

    # Set appropriate character colors
    rename_set = 'Veggi_rename_set'
    rename_set = maya.cmds.rename(
        rename_set, '{}_rename_set'.format(character))
    maya.cmds.sets(character, addElement=rename_set)
    patch_set_character(character=character)

    patch_color(character)

    for side in SIDES:
        patch_eye(side, character)
        patch_arm(side)

    # Patch Spine/Pelvis Ribbon
    maya.cmds.parent('c_spine_1_ribbonJnt', 'c_pelvis_anim')

    # Patch Hair
    patch_hair(character)

    # Add Squash Rig on Head (not undoable)
    head_anim = 'c_head_anim'
    head_skin = 'c_head_skin'
    head_children = maya.cmds.listRelatives(
        head_anim, c=True, type='transform')
    head_children.remove(head_skin)
    squash_null = squash.create_squash(head_skin)
    for child in head_children:
        maya.cmds.parent(child, squash_null)

    # Rename body_msh
    patch_rename_body(character)

    # Import en connect corrective blendshapes
    patch_arms_blendshape(character)

    # auto import latest skin
    patch_restore_skin(character)

    # If Angry: Patch Cloud
    if character == 'Angry':
        patch_cloud()

    # auto import latest facial
    patch_import_facial(character)

    for side in SIDES:
        patch_eye_offset(side)

    # # delete useless meshes
    # patch_delete_useless_meshes(character)

    # Patch Teeth
    patch_teeth()

    # Clean Display and outliner
    patch_clean_display()

    logger.info('Done')
    maya.cmds.undoInfo(closeChunk=True)
    return True
