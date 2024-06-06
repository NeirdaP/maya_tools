import functools
from typing import Callable

from maya import cmds
from pymel import core as pm
from pymel.core import Attribute

from smks_core.logging import LOGGER, SPACE, get_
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
                                                            JobsTags, SIDES,
                                                            RIG_COMPOUND_GRP)
from supa.lib.py_tools.projects.JOBS.patches.exceptions import (
    MissingPropsError, NoRigCompoundGrpChildrenError)
from supa.lib.py_tools.projects.JOBS.patches.shared import unlock_lineup_size


def try_report(func: Callable) -> Callable:
    """
    Decorator that catches any exception and adds it to a Report instance if
    provided.
    Args:
        func: The function to be decorated.

    Returns: The decorated function.
    """
    @functools.wraps(func)
    def inner(*args, **kwargs):
        self = args[0]
        try:
            result = func(*args, **kwargs)
            if self.report is not None:
                self.report.add_success(result)
            return result
        except Exception as e:
            if self.report is not None:
                self.report.add_exception(e)
            raise e
    return inner


class CharacterPatcher(object):
    def __init__(self, asset_name: str, tags: list=None, logger=LOGGER):
        super().__init__()
        self.asset_name = asset_name
        self.tags = tags
        self.log = logger
        self.report = Report('Patch')

        self.pymonk_controller = _PymonkSubControllersManager()
        self.pymonk_asset = self.pymonk_controller.asset

        self.kitsu = JobsKitsuController()
        self.casting = self.kitsu.get_asset_casting(self.asset_name)

        self.namespace = NAMESPACE

        print(f'Printing with logger: {self.log}')
        self.log.info(f'self.asset_name: {self.asset_name}')
        self.log.info(f'self.tags: {self.tags}')
        self.log.info(f'self.log: {self.log}')
        self.log.info(f'self.pymonk_controller: {self.pymonk_controller}')
        self.log.info(f'self.pymonk_asset: {self.pymonk_asset}')
        self.log.info(f'self.kitsu: {self.kitsu}')
        self.log.info(f'self.namespace: {self.namespace}')
        print('--------')

        print_list(self.casting, 'casting')

    @property
    def female_attr(self) -> Attribute:
        return pm.PyNode('gender_anim.female')

    @property
    def rig_compound_grp_children(self) -> list:
        """
        Return all transform children of the rig_compound_grp.
        """
        groups = pm.ls(f'{RIG_COMPOUND_GRP}|*', type='transform')
        if not groups:
            raise NoRigCompoundGrpChildrenError('No rig_compound_grp child '
                                                'could be found.')
        return groups

    @try_report
    def set_kid_eyes(self):
        self.log.info('Setting eyes to kid mode.')
        for side in SIDES:
            kid_attr = pm.PyNode(f'{side}_eye_center_anim.kid')
            kid_attr.set(1)

    @try_report
    def set_lineup_size(self, value):
        self.log.info(f'Setting lineup size to: {value} and locking it...')
        unlock_lineup_size()
        pm.setAttr(f'{LINEUP_SIZE_ATTR}', value, lock=True)

    @try_report
    def remove_skin_proxies(self):
        self.log.info(f'Removing skin_proxies...')
        for item in cmds.ls('*skin_prox*'):
            try:
                self.log.info(f'{get_(1)}Removing item: {item} ...')
                cmds.delete(item)
            except Exception as e:
                self.log.warning(str(e))

    @try_report
    def lock_lineup_size(self):
        """Lock the position_anim.lineup_size attribute."""
        self.log.info('Locking lineup size...')
        lineup_attrs = pm.ls(f'{LINEUP_SIZE_ATTR}', r=True)
        assert len(lineup_attrs) == 1, ('Expected only one lineup attribute, '
                                        f'got: {lineup_attrs}.')
        lineup_attrs[0].set(lock=True)

    @try_report
    def _get_removable_limbs_set_from_asset_casting(self) -> list:
        self.log.info('Getting removable_limbs from asset_casting...')
        removable_limb_types_set = []
        for limb_type, props in LIMB_TO_PROP.items():
            self.log.info(f'{get_(1)}- limb_type: {limb_type}, props: {props}')
            if props and self.has_a_prop_cast(props):
                self.log.info(f'{get_(2)}needs a {limb_type}. Keeping '
                              f'{limb_type} limb.')
            else:
                self.log.info(f'{get_(2)}adding limb_type: {limb_type} to the '
                              f'removable_limb_types_set...')
                removable_limb_types_set.append(limb_type)

        print(f'{get_(1)}removable_limb_types_set: ', removable_limb_types_set)
        print_list(removable_limb_types_set, 'removable_limb_types_set')
        return removable_limb_types_set

    @try_report
    def delete_removable_limb_type(self, limb_type: str):
        """
        Delete the PymelLimb to remove all guides and controllers from the
        scene.
        Args:
            limb_type:
        Returns:
        """
        limbs = self.pymonk_asset.filter_limbs(limb_type, side=None,
                                           increment=None)
        self.pymonk_asset.delete_limbs(limbs)

    @try_report
    def _delete_removable_limbs(self, limb_types: set):
        self.log.info(f'Removing {len(limb_types)} limbs')
        for limb_type in limb_types:
            self.delete_removable_limb_type(limb_type)

    @try_report
    def remove_unnecessary_limbs(self):
        self.log.info('Remove unnecessary limbs...')
        removable_limbs = self._get_removable_limbs_set_from_asset_casting()
        print('removable_limbs', removable_limbs)
        print_list(removable_limbs, 'removable_limbs')
        self._delete_removable_limbs(removable_limbs)

    def patch_visibility(self):
        """
        Set visibility to True, for important parts of the rig, such as:
        - facial_anim_grp
        - rig_compound_grp_children
        Returns:

        """
        transforms_to_show = pm.ls('facial_anim_grp')
        for transform in transforms_to_show:
            transform.v.set(True)

        self.log.info('rig_compound_grps:')
        actually_cast = []
        for grp in self.rig_compound_grp_children:
            self.log.info(f'{SPACE}- grp: {grp}')
            children = grp.listRelatives(ad=True, type='transform')
            # children = grp.getChildren()
            if children:
                actually_cast.append(grp.name())
                grp.v.set(True)
                self.log.info(f'{SPACE * 2}Has {len(children)} children:')
                for child in children:
                    self.log.info(f'{SPACE * 3}{child}')
                    child.v.set(True)
            else:
                self.log.info(f'{SPACE * 2}Has no child')
                connections = pm.listConnections(grp)
                self.log.info(f'connections: {connections}')
                if not connections:
                    pm.delete(grp)
        return actually_cast

    @try_report
    def lock_rig(self):
        self.log.info('Locking Rig...')
        nulls = pm.ls('*_null', r=True)
        grps = pm.ls('*_grp', r=True)
        if nulls or grps:
            transforms = nulls + grps
            self.log.info(f'Locking {len(nulls)} nulls and {len(grps)} grps...')
            for transform in transforms:
                self.log.info(f'Locking {transform}\'s attrs...')
                attrs = []
                for channel in 'trs':
                    for axis in 'xyz':
                        attrs.append(f'{transform}.{channel}{axis}')
                for attr in attrs:
                    try:
                        # print(f'Locking attr: {attr}...')
                        lock_attributes((attr, ), lock=True)
                    except RuntimeError as e:
                        self.log.error(f'{e}')

    @try_report
    def woman_lips_patch(self, core_name=f'gender_ctrl', attr_name='female'):
        """Apply roll offset to the foot ik nulls in order to lift the heels at
            a proper height for high heels shoes."""
        self.log.info('Applying woman_lips_patch...')
        attr = pm.PyNode(f'{self.namespace}{core_name}.{attr_name}')
        self.log.info(f'attr: {attr}')
        attr.set(True)

    def connect_female_attr(self):
        pm.connectAttr(self.female_attr, f'{self.namespace}ctrl_anim.Woman')
        self.female_attr.set(0)
        pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)

    @try_report
    def heels_patch(self, core_name=f'foot_ik_null', attr_name='roll_offset',
                    offset=20, prop_name='shoes002'):
        """
        Apply roll offset to the foot ik nulls in order to lift the heels at a
        proper height for high heels shoes.
        """
        self.log.info('Applying Heels patch...')
        for side in SIDES:
            self.log.info(f'{SPACE}- side: {side}')
            attribute = pm.PyNode(f'{self.namespace}{side}_{core_name}'
                                  f'.{attr_name}')
            self.log.info(f'{SPACE * 2}attribute: {attribute}')
            self.log.info(f'{SPACE * 2}Setting attribute\'s value to offset: '
                     f'{offset}')
            attribute.set(offset)

            expected_namespace = f'{prop_name}_id?'
            geometries = cmds.ls(f'pr_{prop_name}_{side}_msh', recursive=True)
            assert len(geometries) == 1, (f'Expected exactly 1 geometry, got: '
                                          f'{geometries}')
            skin_clusters = get_skin_clusters_from_selection(geometries)
            reset_skin_cluster(skin_clusters)

    def has_a_prop_cast(self, props) -> bool:
        """
        Return a boolean state if character needs a mustache limb or not,
        based on its Kitsu casting and the mustache_props tuple.
        """
        for prop in props:
            self.log.info(f'Checking if {prop} is in casting...')
            if prop in self.casting:
                self.log.info(f'{prop} is in {self.asset_name}\'s casting!')
                return True
        return False

    @try_report
    def check_casting(self, actually_cast):
        missing_props = []
        for cast in self.casting:
            if cast not in actually_cast:
                missing_props.append(cast)

        superfluous_props = []
        for cast in actually_cast:
            if cast not in self.casting:
                superfluous_props.append(cast)

        if superfluous_props:
            amount = len(superfluous_props)
            plural = ' not declared in casting has'
            if amount > 1:
                plural = 's not declared in casting have'
            self.log.warning(f'{len(superfluous_props)} prop{plural} been '
                           f'found: {superfluous_props}')

        if missing_props:
            amount = len(missing_props)
            plural = ' declared in casting is'
            if amount > 1:
                plural = 's declared in casting are'
            raise MissingPropsError(f'{len(missing_props)} prop{plural} '
                                    f'missing: {missing_props}')

    def run(self):
        self.log.info(f'Patching character: {self.asset_name}...')
        if self.asset_name == 'generic02':
            self.log.info('generic02 should not be patched and will be skipped.')
            return

        report = Report('Patch')

        if JobsTags.WOMAN_LIPS in self.tags:
            self.woman_lips_patch(report=report)
            # connect_female_attr()

        if self.kitsu.is_adult(self.asset_name):
            self.log.info(f'Current asset is tagged as an adult and will be '
                        f'upscale to: {ADULT_SIZE}.)')
            self.set_lineup_size(ADULT_SIZE)
        else:
            self.set_kid_eyes()

        if self.kitsu.needs_heels_patch(self.asset_name):
            self.heels_patch()

        self.remove_unnecessary_limbs()
        actually_cast = self.patch_visibility()

        self.check_casting(actually_cast)

        self.remove_skin_proxies()

        self.lock_lineup_size()
        self.lock_rig()

        self.report.print_final_report()
