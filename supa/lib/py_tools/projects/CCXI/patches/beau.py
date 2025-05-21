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
    lod0 = []
    lod1 = []
    lod2 = ['skull_*_1_anim',]
    lod3 = ['?_cheekbone_?_anim',
            '?_dark_circle_?_anim']
    settings = lod0 + lod1 + lod2 + lod3
    for level, anims in enumerate(settings):
        shapes = cmds.listRelatives(anims, s=True)
        if not shapes:
            continue
        LOGGER.info(f'Setting Level of detail: {level} on {len(shapes)}...')
        for shape in shapes:
            cmds.connectAttr(
                    f'level_of_detail_grp.level_of_detail_{level}',
                    f'{shape}.lodVisibility', f=True)


def patch_beau():
    LOGGER.info('Running patch_beau()...')
    _constrain_facial_null()
    _constrain_riveted_anims()
    _set_lod()
