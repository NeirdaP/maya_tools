import functools
from typing import Any, Callable, Iterable, Optional

from maya import cmds
from pymel import core as pm

from smks_core.logging import LOGGER, SPACE
from smks_core.logging.reports import Report
from smks_core.maya.attributes.lock import lock_attributes
from smks_core.maya.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)
from smks_core.maya.deformers.skin_clusters.get.cmds import (
    get_skin_clusters_from_selection)
from smks_core.pymonk.controllers._pymonk_sub_controllers_manager import (
    _PymonkSubControllersManager)
from smks_core.python.lists import print_list

from supa.lib.py_tools.projects.JOBS.kitsu_controller.jobs_kitsu_controller\
    import JobsKitsuController

from supa.lib.py_tools.projects.JOBS.patches.config import (LINEUP_SIZE_ATTR,
                                                            ADULT_SIZE,
                                                            LIMB_TO_PROP,
                                                            NAMESPACE,
                                                            JobsTags)
from supa.lib.py_tools.projects.JOBS.patches.exceptions import (
    MissingPropsError)
from supa.lib.py_tools.projects.JOBS.patches.shared import unlock_lineup_size


def try_report(func: Callable) -> Callable:
    """
    Decorator that catches any exception and adds it to a Report instance if provided.

    :param func: The function to be decorated.
    :return: The decorated function.
    """

    @functools.wraps(func)
    def inner(*args, report: Optional[Any] = None, **kwargs):
        try:
            result = func(*args, **kwargs)
            if report is not None:
                report.add_success(result)
            return result
        except Exception as e:
            if report is not None:
                report.add_error(e)
            return None

    return inner


@try_report
def set_lineup_size(value, logger=LOGGER):
    logger.info(f'Setting lineup size to: {value} and locking it...')
    unlock_lineup_size()
    pm.setAttr(f'{LINEUP_SIZE_ATTR}', value, lock=True)


@try_report
def lock_lineup_size(logger=LOGGER):
    """Lock the position_anim.lineup_size attribute."""
    logger.info('Locking lineup size...')
    lineup_attrs = pm.ls(f'{LINEUP_SIZE_ATTR}', r=True)
    assert len(lineup_attrs) == 1, ('Expected only one lineup attribute, '
                                    f'got: {lineup_attrs}.')
    lineup_attrs[0].set(lock=True)


@try_report
def get_removable_limbs_set_from_asset_casting(casting, logger=LOGGER) -> set:
    removable_limb_types_set = set()
    for limb_type, props in LIMB_TO_PROP.items():
        if asset_needs(casting, props):
            logger.info(f'{SPACE}needs a {limb_type}. '
                        f'Keeping {limb_type} limb.')
        else:
            removable_limb_types_set.add(limb_type)

    print_list(removable_limb_types_set, 'removable_parts_dict')
    return removable_limb_types_set


def delete_removable_limb_type(limb_type: str, logger=LOGGER):
    """
    Delete the PymelLimb to remove all guides and controllers from the scene.
    Args:
        limb_type:
        logger:

    Returns:

    """
    pymonk_controller = _PymonkSubControllersManager()
    asset = pymonk_controller.asset
    limbs = asset.filter_limbs(limb_type, side=None, increment=None)
    asset.delete_limbs(limbs)


@try_report
def delete_removable_limbs(limb_types: Iterable):
    for limb_type in limb_types:
        delete_removable_limb_type(limb_type)

def get_rig_compound_grps():
    return pm.ls('generic02|rig_root_grp|rig_compound_grp|*')

def patch_visibility(logger=LOGGER):

    transforms_to_show = pm.ls('facial_anim_grp')
    for transform in transforms_to_show:
        transform.v.set(True)

    logger.info('rig_compound_grps:')
    actually_cast = []
    for grp in get_rig_compound_grps():
        logger.info(f'{SPACE}- grp: {grp}')
        children = grp.listRelatives(ad=True, type='transform')
        # children = grp.getChildren()
        if children:
            actually_cast.append(grp.name())
            grp.v.set(True)
            logger.info(f'{SPACE * 2}Has {len(children)} children:')
            for child in children:
                logger.info(f'{SPACE * 3}{child}')
                child.v.set(True)
        else:
            logger.info(f'{SPACE * 2}Has no child')
            # pm.delete(grp)
    return actually_cast


@try_report
def lock_rig(logger=LOGGER):
    logger.info('Locking Rig...')
    nulls = pm.ls('*_null', r=True)
    grps = pm.ls('*_grp', r=True)
    if nulls or grps:
        transforms = nulls + grps
        logger.info(f'Locking {len(nulls)} nulls and {len(grps)} grps...')
        for transform in transforms:
            logger.info(f'Locking {transform}\'s attrs...')
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append(f'{transform}.{channel}{axis}')
            for attr in attrs:
                try:
                    # print(f'Locking attr: {attr}...')
                    lock_attributes((attr, ), lock=True)
                except RuntimeError as e:
                    logger.error(f'{e}')


@try_report
def woman_lips_patch(namespace=NAMESPACE, core_name=f'gender_ctrl',
                attr_name='female', logger=LOGGER):
    """Apply roll offset to the foot ik nulls in order to lift the heels at
        a proper height for high heels shoes."""
    logger.info('Applying woman_lips_patch...')
    attr = pm.PyNode(f'{namespace}{core_name}.{attr_name}')
    logger.info(f'attr: {attr}')
    attr.set(True)


def connect_female_attr(namespace=''):
    female_attr = pm.PyNode('gender_anim.female')
    pm.connectAttr(female_attr, f'{namespace}ctrl_anim.Woman')
    female_attr.set(0)
    pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)


@try_report
def heels_patch(namespace=NAMESPACE, sides='lr',
                core_name=f'foot_ik_null',
                attr_name='roll_offset', offset=20, prop_name='shoes002',
                logger=LOGGER):
    """Apply roll offset to the foot ik nulls in order to lift the heels at
    a proper height for high heels shoes."""
    logger.info('Applying Heels patch...')
    for side in sides:
        logger.info(f'{SPACE}- side: {side}')
        attribute = pm.PyNode(f'{namespace}{side}_{core_name}.{attr_name}')
        logger.info(f'{SPACE * 2}attribute: {attribute}')
        logger.info(f'{SPACE * 2}Setting attribute\'s value to offset: {offset}')
        attribute.set(offset)

        expected_namespace = f'{prop_name}_id?'
        geometries = cmds.ls(f'pr_{prop_name}_{side}_msh', recursive=True)
        assert len(geometries) == 1, (f'Expected exactly 1 geometry, got: '
                                      f'{geometries}')
        skin_clusters = get_skin_clusters_from_selection(geometries)
        reset_skin_cluster(skin_clusters)


def asset_needs(casting: tuple, valid_values) -> bool:
    """
    Return a boolean state if character needs a mustache limb or not,
    based on its Kitsu casting and the mustache_props tuple.
    """
    return any([_ in casting for _ in valid_values])


@try_report
def check_casting(casting, actually_cast):
    missing_props = []
    for cast in casting:
        if cast not in actually_cast:
            missing_props.append(cast)

    superfluous_props = []
    for cast in actually_cast:
        if cast not in casting:
            superfluous_props.append(cast)

    if superfluous_props:
        amount = len(superfluous_props)
        plural = ' not declared in casting has'
        if amount > 1:
            plural = 's not declared in casting have'
        LOGGER.warning(f'{len(superfluous_props)} prop{plural} been found: '
                       f'{superfluous_props}')

    if missing_props:
        amount = len(missing_props)
        plural = ' declared in casting is'
        if amount > 1:
            plural = 's declared in casting are'
        raise MissingPropsError(f'{len(missing_props)} prop{plural} missing:'
                                f' {missing_props}')


def patch_character(asset_name: str, tags: list, logger=LOGGER):
    logger.info(f'Patching character: {asset_name}...')

    report = Report('Patch')

    if JobsTags.WOMAN_LIPS in tags:
        woman_lips_patch(logger=logger, report=report)
        # connect_female_attr()

    kitsu_controller = JobsKitsuController()

    # if JobsTags.ADULT in tags:
    if kitsu_controller.is_adult(asset_name):
        logger.info(f'Current asset is tagged as an adult and will be '
                    f'upscale to: {ADULT_SIZE}.)')
        set_lineup_size(ADULT_SIZE, logger=logger)

    if kitsu_controller.needs_heels_patch(asset_name):
        heels_patch(logger=logger)

    casting = kitsu_controller.get_asset_casting(asset_name)
    print_list(casting, 'casting')
    removable_limbs = get_removable_limbs_set_from_asset_casting(casting,
                                                                 logger=logger)
    delete_removable_limbs(removable_limbs)
    actually_cast = patch_visibility(logger=logger)

    check_casting(casting, actually_cast)

    lock_lineup_size()
    lock_rig(logger=logger)
