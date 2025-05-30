from maya import cmds

from smks_core.src.logging import LOGGER, get_


def _parent_and_scale_constrain_items(*items: str):
    cmds.parentConstraint(*items, mo=True)
    cmds.scaleConstraint(*items)


def _constrain_facial_null():
    LOGGER.info('Constraining facial null...')
    _parent_and_scale_constrain_items('head_1_anim',
                                      'head_1_anim_constraint_null')


def _constrain_riveted_anims():
    LOGGER.info('Constraining riveted anims...')
    settings = [('police_badge_1_null_rivet_geo_rivet', 'police_badge_1_null'),
                ('belt_front_rivet', 'belt_front_1_null'),
                ('belt_back_rivet', 'belt_back_1_null'),
                ('l_belt_rivet', 'l_belt_1_null'),
                ('r_belt_rivet', 'r_belt_1_null'), ]
    for rivet, null in settings:
        LOGGER.info(f'{get_(1)}Parent Constraining rivet>null: {rivet} > '
                    f'{null}')
        cmds.parentConstraint(rivet, null, mo=True)


def _set_lod():
    lod1 = ['nose*_anim',]
    lod2 = ['skull_*_1_anim',
            '?_cheek*_anim',
            '?_cheekbone_*_anim',
            '?_uppereyelid_crease_*_anim',
            '?_dark*circle_*_anim',
            '?_*lip_*_1_anim',
            '*mustache*anim',
            '?_*_bend?_*_tangent_anim',
            ]
    lod3 = ['?_nostril*_anim',
            '?_shoulder_badge*_anim',
            '*belt*_anim',
            '?_eyebrow*micro*_anim',
            ]

    for i, anims in enumerate([lod1, lod2, lod3]):
        level = i + 1
        if not anims:
            continue


        shapes = cmds.listRelatives(anims, s=True)
        if not shapes:
            continue

        LOGGER.info(f'Setting Level of detail: {level} on {len(shapes)}...')
        for shape in shapes:
            cmds.connectAttr(
                    f'level_of_detail_grp.level_of_detail_{level}',
                    f'{shape}.lodVisibility', f=True)


def _disconnect_inv_scale():
    """
    Disconnect some joint inverse scale connexions to propagate scale properly.
    """
    tuples = [
        ('nose_1_skin', 'l_nostril_1_skin'),
        ('nose_1_skin', 'r_nostril_1_skin'),
        ('skull_down_1_skin', 'jaw_fix_skin'),
        ('skull_down_1_skin', 'jaw_1_skin'),
        ('squint_1_skin', 'l_uppereyelid_1_skin'),
        ('squint_1_skin', 'r_uppereyelid_1_skin'),
        ('squint_1_skin', 'l_lowereyelid_1_skin'),
        ('squint_1_skin', 'r_lowereyelid_1_skin'),
    ]
    for source, dest in tuples:
        source_attr = f'{source}.scale'
        dest_attr = f'{dest}.inverseScale'
        LOGGER.info(f'Disconnecting: {source_attr} -/ /-> {dest_attr}')
        cmds.disconnectAttr(source_attr, dest_attr)


def _connect_lips_transform_nulls():
    """
    Connect
    ('l_upperlip_in_0_fk_orig_leader_null', 'l_upperlip_in_0_fk_orig_null'),
    ('r_upperlip_in_0_fk_orig_leader_null', 'r_upperlip_in_0_fk_orig_null'),
    ('l_lowerlip_in_0_fk_orig_leader_null', 'l_lowerlip_in_0_fk_orig_null'),
    ('r_lowerlip_in_0_fk_orig_leader_null', 'r_lowerlip_in_0_fk_orig_null'),

    Returns:
    """
    for side in 'lr':
        for lip in ('upper', 'lower'):
            radical = 'lip_in_0_fk_orig_'
            leader_null = f'{side}_{lip}{radical}leader_null'
            null = f'{side}_{lip}{radical}null'
            for channel in 'trs':
                source_attr = f'{leader_null}.{channel}'
                dest_attr = f'{null}.{channel}'
                LOGGER.info(f'Connecting: {source_attr} --> {dest_attr}')
                cmds.connectAttr(source_attr, dest_attr)


def patch_beau():
    LOGGER.info('Running patch_beau()...')
    _constrain_facial_null()
    _constrain_riveted_anims()
    _set_lod()
    _disconnect_inv_scale()
    # _connect_lips_transform_nulls()
