from pymel import core as pm

from smks_core.logging import LOGGER, SPACE
from smks_core.maya.attributes.lock import lock_attributes
from smks_core.pymonk.controllers._pymonk_sub_controllers_manager import (
    _PymonkSubControllersManager)
from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.python.lists import print_list

from supa.lib.py_tools.projects.JOBS.kitsu_controller.jobs_kitsu_controller\
    import JobsKitsuController

from supa.lib.py_tools.projects.JOBS.patches.config import (LINEUP_SIZE_ATTR,
                                                            LimbType,
                                                            ADULT_SIZE,
                                                            MUSTACHE_PROPS,
                                                            LIMB_TO_PROP)
from supa.lib.py_tools.projects.JOBS.patches.shared import unlock_lineup_size


def set_lineup_size(value):
    LOGGER.info(f'Setting lineup size to: {value} and locking it...')
    unlock_lineup_size()
    pm.setAttr(f'{LINEUP_SIZE_ATTR}', value, lock=True)


def lock_lineup_size():
    """Lock the position_anim.lineup_size attribute."""
    LOGGER.info('Locking lineup size...')
    lineup_attrs = pm.ls(f'{LINEUP_SIZE_ATTR}', r=True)
    assert len(lineup_attrs) == 1, ('Expected only one lineup attribute, '
                                    f'got: {lineup_attrs}.')
    lineup_attrs[0].set(lock=True)


def get_removable_limbs_set(casting) -> set:
    removable_limbs_set = set()
    for limb_type, props in LIMB_TO_PROP.items():
        if asset_needs(casting, props):
            LOGGER.info(f'{SPACE}needs a {limb_type}. '
                        f'Keeping {limb_type} limb.')
        else:
            removable_limbs_set.add(limb_type)

    print_list(removable_limbs_set, 'removable_parts_dict')
    return removable_limbs_set


def delete_removable_limbs(limb_type: str= LimbType.MUSTACHE):
    LOGGER.error('Please implement mustache patch.')
    pymonk_controller = _PymonkSubControllersManager()
    asset = pymonk_controller.asset
    mustache_limb = asset.get_limb_models_of_type(limb_type, side=None,
                                                  increment=None,
                                                  cached_limb_models=(),
                                                  ignore_referenced=True)
    children = mustache_limb.children
    if children:
        print_list(children, 'mustache_children_limbs')
        LOGGER.warning(f'Removing limb: {mustache_limb} and its '
                       f'{len(children)} children.')
    mustache_limb.delete()


def lock_rig():
    nulls = pm.ls('*_null', r=True)
    grps = pm.ls('*_grp', r=True)
    if nulls or grps:
        transforms = nulls + grps
        print(f'Locking {len(nulls)} nulls and {len(grps)} grps...')
        for transform in transforms:
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append(f'{transform}.{channel}{axis}')
            for attr in attrs:
                try:
                    print(f'Locking attr: {attr}...')
                    lock_attributes((attr, ), lock=True)
                except RuntimeError as e:
                    print(f'str({e})')


def woman_lips_patch(namespace='generic02_id1:', core_name=f'gender_ctrl',
                attr_name='female'):
    """Apply roll offset to the foot ik nulls in order to lift the heels at
        a proper height for high heels shoes."""
    pm.PyNode(f'{namespace}{core_name}.{attr_name}').set(True)


def heels_patch(namespace='generic02_id1:', sides='lr',
                core_name=f'foot_ik_null',
                attr_name='roll_offset', offset=20):
    """Apply roll offset to the foot ik nulls in order to lift the heels at
    a proper height for high heels shoes."""
    for side in sides:
        pm.PyNode(f'{namespace}{side}_{core_name}.{attr_name}').set(offset)


def asset_needs(casting: tuple, valid_values) -> bool:
    """
    Return a boolean state if character needs a mustache limb or not,
    based on its Kitsu casting and the mustache_props tuple.
    """
    return any([_ in casting for _ in valid_values])


def delete_limb():
    maya_limb_model_manager = MayaLimbModelManager()
    mustache_limbs = maya_limb_model_manager.filter_limbs(JobsTags.MUSTACHE,
                                                          side=None,
                                                          increment=None,
                                                          namespace=None)
    for limb in mustache_limbs:
        limb.delete()


class JobsTags:
    ADULT = 'adult'
    MUSTACHE = 'mustache'
    HEELS = 'heels'
    WOMAN_LIPS = 'woman_lips'


def connect_female_attr(namespace=''):
    female_attr = pm.PyNode('gender_anim.female')
    pm.connectAttr(female_attr, f'{namespace}ctrl_anim.Woman')
    female_attr.set(0)
    pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)


def patch_character(asset_name: str, tags: list):
    LOGGER.info(f'Patching character: {asset_name}...')

    if JobsTags.ADULT in tags:
        LOGGER.info(f'Current asset is tagged as an adult and will be '
                    f'upscaled to: {ADULT_SIZE}.)')
        set_lineup_size(ADULT_SIZE)

    if JobsTags.HEELS in tags:
        heels_patch()

    if JobsTags.WOMAN_LIPS in tags:
        woman_lips_patch()

    kitsu_controller = JobsKitsuController()
    casting = kitsu_controller.get_asset_casting(asset_name)
    print_list(casting, 'casting')

    removable_limbs = get_removable_limbs_set(casting)

    delete_removable_limbs(removable_limbs)

    lock_lineup_size()
    lock_rig()
