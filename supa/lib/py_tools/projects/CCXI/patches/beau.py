from maya import cmds

from smks_core.src.logging import LOGGER


def _parent_and_scale_constrain_items(*items: str):
    cmds.parentConstraint(*items, mo=True)
    cmds.scaleConstraint(*items)


def patch_beau():
    LOGGER.info('Running patch_beau()...')
    _parent_and_scale_constrain_items('head_1_anim',
                                      'head_1_anim_constraint_null')
    cmds.parentConstraint('police_badge_1_null_rivet_geo_rivet',
                          'police_badge_1_null', mo=True)
