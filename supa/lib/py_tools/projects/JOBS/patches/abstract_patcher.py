import os
from pathlib import Path

import pymel.core as pm
from maya import cmds
from pymel.core import Attribute

from smks_core.src.file.tools import get_constant_from_file_ast
from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging import LOGGER, get_
from smks_core.src.logging.report import Report
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.lock import lock_attributes
from smks_core.src.maya.rigging.reset_attributes import (get_reset_data_dict,
                                                         store_reset_data)
from smks_core.src.pipe.kabaret.burrow.exceptions import BakeOutputError
from smks_core.src.pymonk.controllers.pymonk_sub_controllers_manager import (
    PymonkSubControllersManager)
from supa.lib.py_tools.projects.JOBS.decorators import try_report
from supa.lib.py_tools.projects.JOBS.kitsu_controller.jobs_kitsu_controller\
    import JobsKitsuController
from supa.lib.py_tools.projects.JOBS.patches.config import (LINEUP_SIZE_ATTR,
                                                            NAMESPACE,
                                                            DEFAULT_SIZE)
from supa.lib.py_tools.projects.JOBS.patches.exceptions import (
    MissingPropsError, NoRigCompoundGrpChildrenError)


class AbstractPatcher(object):
    def __init__(self, asset_name: str, tags: list=None, logger=LOGGER):
        super().__init__()
        self.asset_name = asset_name
        self.tags = tags
        self.log = logger
        self.report = Report('Patch', item_type='item')
        self.namespace = NAMESPACE
        self.pymonk_controller = PymonkSubControllersManager()
        self.pymonk_asset = self.pymonk_controller.asset
        self.kitsu = JobsKitsuController()
        self.casting = self.kitsu.get_asset_casting(self.asset_name)

        # private attributes (properties)
        self._hook_scripts_path = Path('M:', os.path.sep, 'KABARET_PROJECTS',
                                       'JOBS', 'COMMON_RESOURCES',
                                       'hook_scripts', 'VERSIONS')
        self._lineup_attr = self.maya_attr('position_anim.lineupSize')

        print(f'Printing with logger: {self.log}')
        self.log.info(f'self.asset_name: {self.asset_name}')
        self.log.info(f'self.tags: {self.tags}')
        self.log.info(f'self.log: {self.log}')
        self.log.info(f'self.namespace: {self.namespace}')
        self.log.info(f'self.pymonk_controller: {self.pymonk_controller}')
        self.log.info(f'self.pymonk_asset: {self.pymonk_asset}')
        self.log.info(f'self.kitsu: {self.kitsu}')
        self.log.info('-------------')

    # region Properties
    @property
    def hook_scripts_path(self):
        return self._hook_scripts_path

    @property
    def lineup_attr(self) -> Attribute:
        return self._lineup_attr

    @property
    def rig_compound_grp(self) -> str:
        raise NotImplementedError('Please override to return the appropriate '
                                  'long name.')

    @property
    def msh_grp(self) -> str:
        return 'msh_grp'

    @property
    def rig_compound_grp_children(self) -> list:
        """
        Return all transform children of the rig_compound_grp.
        """
        groups = pm.ls(f'{self.rig_compound_grp}|*', type='transform')
        if not groups:
            raise NoRigCompoundGrpChildrenError('No rig_compound_grp child '
                                                'could be found.')
        return groups

    @property
    def general_settings(self):
        return [('l_eye_center_anim.auto_squash', 1),
                ('r_eye_center_anim.auto_squash', 1), ]
    # endregion

    # region Static Methods
    @staticmethod
    def hide_and_show_rig_grps():
        settings = {
            'system_grp'          : False,
            'additional_rig_grp': False,
            'additional_system_grp': False,
            'anim_grp'            : True,
            'additional_anim_grp': True,
        }
        for name, visibility_state in settings.items():
            for item in pm.ls(name):
                item.v.set(visibility_state)

    @staticmethod
    def delete_guides_grp():
        cmds.delete(cmds.ls('guides_grp'))
    # endregion

    # region Public Methods
    def maya_attr(self, node_attr) -> Attribute:
        assert '.' in node_attr, 'Expected attr name including .'
        return pm.PyNode(f'{self.namespace}{node_attr}')

    @try_report
    def lock_rig(self):
        self.log.info('Locking Rig...')
        items_to_lock = pm.ls('*_null', '*_grp', '*_msh', r=True,
                              type='transform')
        if items_to_lock:
            self.log.info(f'Locking {len(items_to_lock)} nulls and '
                          f'{len(items_to_lock)} grps...')
            for transform in items_to_lock:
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
    def lock_lineup_size(self):
        """Lock the position_anim.lineup_size attribute."""
        self.log.info('Locking lineup size...')
        lineup_attrs = pm.ls(f'{LINEUP_SIZE_ATTR}', r=True)
        assert len(lineup_attrs) == 1, ('Expected only one lineup attribute, '
                                        f'got: {lineup_attrs}.')
        lineup_attrs[0].set(lock=True)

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
    def set_general_settings(self):
        for attribute, value in self.general_settings:
            self._store_and_set_attr(attribute, value)

    @try_report
    def remove_unnecessary_limbs(self):
        self.log.info('Remove unnecessary limbs...')
        removable_limbs = self._get_removable_limbs_set_from_asset_casting()
        print_list(removable_limbs, 'removable_limbs')
        self._delete_removable_limbs(removable_limbs)

    def apply_patch_stamp(self):
        self.log.info('Applying patch stamp...')
        item = '|rig_root_grp'
        attr_name = 'patch_stamp'
        attr = add_attr(item, MayaAttributeType.STRING, attr_name)
        attr.set(f'Successfully applied {self.__class__.__name__}')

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
            self.log.info(f'{get_(1)}- grp: {grp}')
            children = grp.listRelatives(ad=True, type='transform')
            # children = grp.getChildren()
            if children:
                actually_cast.append(grp.name())
                grp.v.set(True)
                self.log.info(f'{get_(2)}Has {len(children)} children:')
                for child in children:
                    self.log.info(f'{get_(3)}{child}')
                    try:
                        child.v.set(True)
                    except Exception as e:
                        self.log.warning(str(e))
            else:
                self.log.info(f'{get_(2)}Has no child')
                connections = pm.listConnections(grp)
                self.log.info(f'connections: {connections}')
                if not connections:
                    pm.delete(grp)
        return actually_cast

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
    def set_lineup_size(self):
        size = self._get_size_value()
        self.log.info(f'Setting lineup size to: {size} and locking it...')
        self.log.info(f'{get_(1)}Setting {self.lineup_attr} to value: {size}.')
        self.lineup_attr.set(lock=False)
        self.lineup_attr.set(size, lock=True)

    @try_report
    def set_casting_conditional_settings(self):
        """Activate fix based on casting props."""
        conditional_settings = self._get_hook_constant('conditional_settings')
        self.log.info('Conditional settings')
        for props_shopping, settings_dict in conditional_settings:
            self.log.info(f'props_shopping: {props_shopping}')
            if all([prop in self.casting for prop in props_shopping]):
                self.log.info(f'Using settings_dict: {settings_dict}')
                for attr, value in settings_dict.items():
                    self.log.info(f'Setting {attr} to {value}...')
                    self._store_and_set_attr(attr, value)

    @try_report
    def set_asset_specific_settings(self):
        character_settings = self._get_hook_constant('character_settings')
        for attr, value in character_settings.get(self.asset_name, []):
            self.log.info(f'Setting {attr} to {value}...')
            self._store_and_set_attr(attr, value)

    @try_report
    def delete_removable_limb_type(self, limb_type: str):
        """
        Delete the PymelLimb to remove all guides and controllers from the
        scene.
        Args:
            limb_type:
        Returns:
        """
        self.log.info(f'Deleting removable limb_type: {limb_type} ...')
        limbs = self.pymonk_asset.filter_limbs(limb_label=limb_type,
                                               build_type=limb_type, side=None,
                                               increment=None)
        self.log.info(f'{get_(1)}limbs: {limbs}')
        self.pymonk_asset.delete_limbs(limbs)

    @try_report
    def check_bake_output(self):
        bake_output_name = f'{self.asset_name}_bake_output'
        members = cmds.sets(bake_output_name, q=True)
        self.log.info(f'{bake_output_name} members:')
        for member in members:
            self.log.info(member)
        namespace = ''
        expected_nodes = [self.msh_grp, self.rig_compound_grp]
        for node_name in expected_nodes:
            item = f'{namespace}{node_name}'
            if item not in members:
                raise BakeOutputError(f'Expected {item} to be a member of the '
                                      f'{bake_output_name} set.')

    def run(self):
        self.lock_lineup_size()

        self.lock_rig()

        self.report.print_final_report()

        self.apply_patch_stamp()
    # endregion

    # region Private Methods
    def _get_size_value(self):
        return DEFAULT_SIZE

    def _store_and_set_attr(self, attr: str, value):
        """
        TODO - Move to maya.attributes
        Args:
            attr:
            value:

        Returns:

        """
        node, attr_name = attr.split('.')
        reset_data = get_reset_data_dict(node)
        self.log.info(f'reset_data: {reset_data}')
        reset_data[attr_name] = value
        self.log.info(f'reset_data: {reset_data}')
        store_reset_data(f'{node}', reset_data)
        self.log.info(f'Setting attr: {attr} to value: {value}.')
        cmds.setAttr(attr, value)

    @try_report
    def _delete_removable_limbs(self, limb_types: set):
        self.log.info(f'Removing {len(limb_types)} limbs')
        limbs_set = set()
        for limb_type in limb_types:
            self.log.info(f'limb_type: {limb_type}')
            if ' ' in limb_type:
                raise ValueError('limb_type cannot contain any white space.')
            result = self.pymonk_asset.filter_limbs(limb_label=limb_type,
                                                    build_type=limb_type,
                                                    side=None,
                                                    increment=None)
            self.log.info(f'result: {result}')
            if result:
                limbs_set.update(set(result))
            # self.delete_removable_limb_type(limb_type)
        limbs = list(limbs_set)
        self.log.info(f'{get_(1)}limbs: {limbs}')
        self.pymonk_asset.delete_limbs(limbs)

    def _get_hook_script(self, name: str):
        return Path(self.hook_scripts_path, f'{name}.VALID.py')

    def _get_hook_constant(self, name: str):
        hook_path = self._get_hook_script(name.lower())
        return get_constant_from_file_ast(hook_path, name.upper())

    def _has_a_prop_cast(self, props) -> bool:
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
    def _get_removable_limbs_set_from_asset_casting(self) -> list:
        self.log.info('Getting removable_limbs from asset_casting...')
        removable_limb_types_set = []
        limb_to_prop = self._get_hook_constant('limb_to_prop_dict')
        assert isinstance(limb_to_prop, dict), ('Expected a LIMB_TO_PROP '
                                                f'dict, got: {limb_to_prop}.')

        for limb_type, props in limb_to_prop.items():
            self.log.info(f'{get_(1)}- limb_type: {limb_type}, props: {props}')
            if props and self._has_a_prop_cast(props):
                self.log.info(f'{get_(2)}needs a {limb_type}. Keeping '
                              f'{limb_type} limb.')
            else:
                self.log.info(f'{get_(2)}adding limb_type: {limb_type} to the '
                              f'removable_limb_types_set...')
                removable_limb_types_set.append(limb_type)

        print(f'{get_(1)}removable_limb_types_set: ', removable_limb_types_set)
        print_list(removable_limb_types_set, 'removable_limb_types_set')
        return removable_limb_types_set
    # endregion
