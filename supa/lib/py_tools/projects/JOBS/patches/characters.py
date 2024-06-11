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
                                                            RIG_COMPOUND_GRP,
                                                            DEFAULT_SIZE)
from supa.lib.py_tools.projects.JOBS.patches.exceptions import (
    MissingPropsError, NoRigCompoundGrpChildrenError)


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

        self._lineup_attr = self.maya_attr('position_anim.lineupSize')
        self._eyelashes_attr = self.maya_attr('lod_anim.eyelashes')
        self._woman_lips_attr = self.maya_attr('lod_anim.woman_lips')
        # self._woman_lips_attr = self.maya_attr('gender_ctrl.female')
        # self._female_attr = self.maya_attr('gender_anim.female')

        self.log.info(f'self.eyelashes_attr: {self.eyelashes_attr}')
        self.log.info(f'self.lineup_attr: {self.lineup_attr}')
        self.log.info(f'self.woman_lips_attr: {self.woman_lips_attr}')

        self._is_adult = self.kitsu.is_adult(self.asset_name)
        self._is_woman = self.kitsu.is_woman(self.asset_name)
        self._has_eyelashes = self.kitsu.has_eyelashes(self.asset_name)
        self._has_heels = self.kitsu.needs_heels_patch(self.asset_name)

        self.log.info(f'self.is_adult: {self.is_adult}')
        self.log.info(f'self.is_woman: {self.is_woman}')
        self.log.info(f'self.has_heels: {self.has_heels}')
        self.log.info(f'self.has_eyelashes: {self.has_eyelashes}')

        print_list(self.casting, 'casting')

    def maya_attr(self, node_attr) -> Attribute:
        assert '.' in node_attr, 'Expected attr name including .'
        return pm.PyNode(f'{self.namespace}{node_attr}')

    @property
    def is_adult(self) -> bool:
        return self._is_adult

    @property
    def is_woman(self) -> bool:
        return self._is_woman

    @property
    def has_heels(self) -> bool:
        return self._has_heels

    @property
    def has_eyelashes(self) -> bool:
        return self._has_eyelashes

    @property
    def female_attr(self) -> Attribute:
        return self._female_attr

    @property
    def eyelashes_attr(self) -> Attribute:
        return self._eyelashes_attr

    @property
    def lineup_attr(self) -> Attribute:
        return self._lineup_attr

    @property
    def woman_lips_attr(self) -> Attribute:
        return self._woman_lips_attr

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
    def set_eyes(self):
        value = 1 - self.is_adult
        self.log.info(f'Setting eyes to {value}.')
        for side in SIDES:
            kid_attr = self.maya_attr(f'{side}_eye_center_anim.kid')
            self.log.info(f'{get_(1)}Setting {kid_attr} to value: {value}.')
            kid_attr.set(value)

    def _get_size_value(self):
        if self.is_adult:
            self.log.info(f'Current asset is tagged as an adult and will be '
                          f'upscale to: {ADULT_SIZE}.)')
            return ADULT_SIZE
        else:
            return DEFAULT_SIZE

    @try_report
    def set_lineup_size(self):
        size = self._get_size_value()
        self.log.info(f'Setting lineup size to: {size} and locking it...')
        self.log.info(f'{get_(1)}Setting {self.lineup_attr} to value: {size}.')
        self.lineup_attr.set(lock=False)
        self.lineup_attr.set(size, lock=True)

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
        print_list(removable_limbs, 'removable_limbs')
        self._delete_removable_limbs(removable_limbs)

    @try_report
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
    def woman_lips_patch(self):
        """Apply roll offset to the foot ik nulls in order to lift the heels at
            a proper height for high heels shoes."""
        self.log.info('Applying woman_lips_patch...')
        value = self.is_woman
        self.log.info(f'Setting female_attr: {self.female_attr} to value: '
                      f'{value}')
        self.female_attr.set(value)

    def connect_female_attr(self):
        pm.connectAttr(self.female_attr,
                       f'{self.namespace}ctrl_anim.Woman')
        self.female_attr.set(0)
        pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)

    @try_report
    def set_heels_patch(self, core_name=f'foot_ik_null',
                        attr_name='roll_offset', offset=20,
                        prop_name='shoes002'):
        """
        Apply roll offset to the foot ik nulls in order to lift the heels at a
        proper height for high heels shoes.
        """
        if self.has_heels:
            self.log.info('Applying Heels patch...')
            for side in SIDES:
                self.log.info(f'{SPACE}- side: {side}')
                attribute = pm.PyNode(f'{self.namespace}{side}_{core_name}'
                                      f'.{attr_name}')
                self.log.info(f'{SPACE * 2}attribute: {attribute}')
                self.log.info(f'{SPACE * 2}Setting attribute\'s value to '
                              f'offset: {offset}')
                attribute.set(offset)

                expected_namespace = f'{prop_name}_id?'
                geometries = cmds.ls(f'pr_{prop_name}_{side}_msh',
                                     recursive=True)
                assert len(geometries) == 1, (f'Expected exactly 1 geometry, '
                                              f'got: {geometries}')
                skin_clusters = get_skin_clusters_from_selection(geometries)
                reset_skin_cluster(skin_clusters)

    def has_a_prop_cast(self, props) -> bool:
        """
        Return a boolean state if character needs a mustache limb or not,
        based on its Kitsu casting and the mustache_props tuple.
        """
        print_list(self.casting, 'self.casting')
        for prop in props:
            self.log.info(f'Checking if {prop} is in casting...')
            if prop in self.casting:
                self.log.info(f'{get_(1)}{prop} is in {self.asset_name}\'s '
                              f'casting!')
                return True
            self.log.info(f'{get_(1)}{prop} is not in {self.asset_name}\'s '
                          f'casting!')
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

    @try_report
    def set_eyelashes(self):
        self.log.info(f'Setting eyelashes to: {self.is_woman}')
        self.eyelashes_attr.set(self.is_woman)

    @try_report
    def set_woman_lips(self):
        self.woman_lips_patch()
        self.connect_female_attr()


    def run(self):
        self.log.info(f'Patching character: {self.asset_name}...')
        if self.asset_name == 'generic02':
            self.log.info('generic02 should not be patched and will be skipped.')
            return

        self.set_eyes()
        self.set_lineup_size()
        self.set_eyelashes()
        # self.set_woman_lips()
        self.set_heels_patch()

        self.remove_unnecessary_limbs()
        actually_cast = self.patch_visibility()

        self.check_casting(actually_cast)

        self.remove_skin_proxies()

        self.lock_lineup_size()

        self.lock_rig()

        self.report.print_final_report()
