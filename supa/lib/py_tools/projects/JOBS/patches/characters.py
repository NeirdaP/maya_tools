from pathlib import Path

from maya import cmds
from pymel import core as pm
from pymel.core import Attribute

from smks_core.logging import SPACE, get_

from smks_core.file.tools import get_constant_from_file_ast

from smks_core.maya.constraints.get.cmds import get_constraint_leaders
from smks_core.maya.constraints.get.pymel import get_incoming_constraint
from smks_core.maya.constraints.enums import ConstraintType
from smks_core.maya.nodes.deformers.skin_clusters.get.cmds import \
    get_skin_clusters_from_selection
from smks_core.maya.nodes.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)

from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.maya.rigging.reset_attributes import (store_reset_data,
                                                     get_reset_data_dict)
from smks_core.pipe.kabaret.burrow.exceptions import BakeOutputError
from smks_core.pymonk.controllers._pymonk_sub_controllers_manager import (
    _PymonkSubControllersManager)
from smks_core.pymonk.maya.limb_tools import delete_limbs
from smks_core.python.lists import print_list
from supa.lib.py_tools.projects.JOBS.decorators import try_report
from smks_core.pymonk.api.assets import reset_all_assets_controllers_cmds

from supa.lib.py_tools.projects.JOBS.kitsu_controller.jobs_kitsu_controller\
    import JobsKitsuController
from supa.lib.py_tools.projects.JOBS.patches.abstract_patcher import (
    AbstractPatcher)

from supa.lib.py_tools.projects.JOBS.patches.config import (ADULT_SIZE,
                                                            NAMESPACE, SIDES,
                                                            RIG_COMPOUND_GRP,
                                                            DEFAULT_SIZE,
                                                            COG_NULL,
                                                            COG_HEELS_POS,
                                                            ADULT_TEETH)
from supa.lib.py_tools.projects.JOBS.patches.exceptions import (
    MissingPropsError, NoRigCompoundGrpChildrenError)
from supa.lib.py_tools.projects.JOBS.patches.shared import set_enum_dv


class CharacterPatcher(AbstractPatcher):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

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

        self._cog_null = pm.PyNode(COG_NULL)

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

        self._has_gloves = self.kitsu.wears_gloves(self.asset_name)

        self.log.info(f'self.is_adult: {self.is_adult}')
        self.log.info(f'self.is_woman: {self.is_woman}')
        self.log.info(f'self.has_heels: {self.has_heels}')
        self.log.info(f'self.has_eyelashes: {self.has_eyelashes}')

        print_list(self.casting, 'casting')

    def _get_hook_script(self, name: str):
        return Path(self.hook_scripts_path, f'{name}.VALID.py')

    def _get_hook_constant(self, name: str):
        hook_path = self._get_hook_script(name.lower())
        return get_constant_from_file_ast(hook_path, name.upper())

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

    def maya_attr(self, node_attr) -> Attribute:
        assert '.' in node_attr, 'Expected attr name including .'
        return pm.PyNode(f'{self.namespace}{node_attr}')

    @property
    def is_adult(self) -> bool:
        """True if character is adult, according to Kitsu, False otherwise."""
        return self._is_adult

    @property
    def is_woman(self) -> bool:
        """
        True if character is a woman, according to Kitsu, False otherwise.
        """
        return self._is_woman

    @property
    def has_heels(self) -> bool:
        """
        True if character has a high heel shoe shopping prop cast,
        False otherwise.
        """
        return self._has_heels

    @property
    def has_gloves(self) -> bool:
        return self._has_gloves

    @property
    def has_eyelashes(self) -> bool:
        """
        True if character is a woman, according to Kitsu, False otherwise.
        """
        return self._has_eyelashes

    @property
    def cog_null(self):
        return self._cog_null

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

    @staticmethod
    def reset_and_lock_xform(name):
        transform_node = pm.PyNode(name)
        pm.xform(transform_node, ws=True, matrix=MAYA_IDENTITY)
        transform_node.t.set(lock=True)
        transform_node.r.set(lock=True)
        transform_node.s.set(lock=True)

    @try_report
    def set_eyes(self):
        for side in SIDES:
            self._store_and_set_attr(attr=f'{side}_eye_center_anim.kid',
                                     value=1 - self.is_adult)
            self.reset_and_lock_xform(f'{side}_eye_anim_grp')

    def _get_teeth_enum_search(self):
        if self.is_adult:
            self.log.info(f'Asset {self.asset_name} is adult.')
            search = ADULT_TEETH
        else:
            self.log.info(f'Asset {self.asset_name} is a child.')
            # search = None
            # for teeth_name, asset_names_list in ASSET_NAME_TO_TEETH.items():
            #     if self.asset_name in asset_names_list:
            #         search = teeth_name
            if self.asset_name.startswith('bernard'):
                search = 'bernard'
            else:
                search = 'mono_discarded'

        self.log.info(f'{get_(1)}Returning teeth: {search}')
        return search

    @try_report
    def set_teeth(self):
        value = None
        self.log.info(f'Setting teeth to {value}.')

        search = self._get_teeth_enum_search()

        for prefix in ('low', 'upp'):
            full_attr = f'{prefix}erteeth_1_anim.geometry_visibility_switch'
            set_enum_dv(full_attr, search)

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
    def set_general_settings(self):
        general_settings = [
            ('c_jaw_anim.shirt_auto_follow', 0),
            ('c_shirt_shoulder_front_auto_follow_10_mdl.input2', 0.3),
            ('l_eye_center_anim.auto_squash', 1),
            ('r_eye_center_anim.auto_squash', 1),
        ]
        for attribute, value in general_settings:
            self._store_and_set_attr(attribute, value)

    @try_report
    def set_casting_conditional_settings(self):
        """Activate fix based on casting props."""
        conditional_settings = self._get_hook_constant('conditional_settings')
        for props_shopping, settings_dict in conditional_settings:
            if all([prop in self.casting for prop in props_shopping]):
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
    def remove_skin_proxies(self):
        self.log.info(f'Removing skin_proxies...')
        for item in cmds.ls('*skin_prox*'):
            try:
                self.log.info(f'{get_(1)}Removing item: {item} ...')
                cmds.delete(item)
            except Exception as e:
                self.log.warning(str(e))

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
                                                build_type=limb_type,
                                                side=None,
                                               increment=None)
        self.log.info(f'{get_(1)}limbs: {limbs}')
        delete_limbs(limbs)

    @try_report
    def _delete_removable_limbs(self, limb_types: set):
        self.log.info(f'Removing {len(limb_types)} limbs')
        limbs_set = set()
        for limb_type in limb_types:
            limbs_set.update(set(self.pymonk_asset.filter_limbs(
                    limb_label=limb_type, build_type=limb_type, side=None,
                    increment=None)))
            # self.delete_removable_limb_type(limb_type)
        limbs = list(limbs_set)
        self.log.info(f'{get_(1)}limbs: {limbs}')
        delete_limbs(limbs)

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
                    try:
                        child.v.set(True)
                    except Exception as e:
                        self.log.warning(str(e))
            else:
                self.log.info(f'{SPACE * 2}Has no child')
                connections = pm.listConnections(grp)
                self.log.info(f'connections: {connections}')
                if not connections:
                    pm.delete(grp)
        return actually_cast

    @staticmethod
    def hide_and_show_rig_grps():
        settings = {'system_grp': False,
                    'additional_rig_grp': False,
                    'anim_grp': True,
                    'additionnal_anim_grp': True,
        }
        for name, visibility_state in settings.items():
            grp = pm.PyNode(name)
            grp.v.set(visibility_state)

    @staticmethod
    def delete_guides_grp():
        cmds.delete(cmds.ls('guides_grp'))

    @try_report
    def woman_lips_patch(self):
        """Apply roll offset to the foot ik nulls in order to lift the heels at
            a proper height for high heels shoes."""
        self.log.info('Applying woman_lips_patch...')
        # value = self.is_woman
        # self.log.info(f'Setting female_attr: {self.female_attr} to value: '
        #               f'{value}')
        # self.female_attr.set(value)

        attr = self.woman_lips_attr
        value = 10 if self.is_woman else 0
        pm.addAttr(attr, e=True, dv=value)
        attr.set(value)

    def connect_female_attr(self):
        pm.connectAttr(self.female_attr,
                       f'{self.namespace}ctrl_anim.Woman')
        self.female_attr.set(0)
        pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)

    def _patch_space_switch_parents(self):
        suffix = '_parent'
        self.log.info('Patching space switch parents...')
        for side in 'lr':
            self.log.info(f'{get_(1)}side: {side}')
            for limb, ref_limb in (('hand', 'chest'), ('foot', 'world')):
                self.log.info(f'{get_(2)}limb: {limb}')
                self.log.info(f'{get_(2)}ref_limb: {ref_limb}')
                base_name = f'{side}_{limb}_ik'
                parents = pm.ls(f'{base_name}*{suffix}')

                ref_parent = None
                for i, parent in enumerate(parents):
                    if ref_limb in parent.shortName():
                        ref_parent = parents.pop(i)
                self.log.info(f'{get_(3)}ref_parent: {ref_parent}')

                ref_matrix = pm.xform(ref_parent, q=True, ws=True, matrix=True)
                self.log.info(f'{get_(4)}ref_matrix: {ref_matrix}')
                for parent in parents:
                    self.log.info(f'{get_(3)}parent: {parent}')

                    pre_matrix = pm.xform(parent, q=True, ws=True,
                                          matrix=True)
                    self.log.info(f'{get_(4)}pre_matrix: {pre_matrix}')

                    pm.xform(parent, ws=True, matrix=ref_matrix)
                    post_matrix = pm.xform(parent, q=True, ws=True,
                                           matrix=True)
                    self.log.info(f'{get_(4)}post_matrix: {post_matrix}')
                    parent_constraint = get_incoming_constraint(
                            parent, ConstraintType.PARENT)
                    leaders = get_constraint_leaders(parent_constraint)
                    pm.parentConstraint(leaders[0],
                                        parent_constraint,
                                        e=True, maintainOffset=True)

                    final_matrix = pm.xform(parent, q=True, ws=True,
                                            matrix=True)
                    self.log.info(f'{get_(4)}final_matrix: {final_matrix}')

    def _patch_cog_null(self):
        """
        Set cog_null's position higher to keep legs tensed when heels offset
        is applied.
        """
        self.log.info('Patching cog_null...')
        self.log.info('Unlocking cog_null translations...')
        self.cog_null.t.set(lock=False)
        self.log.info(f'Setting cog_null translations to: {COG_HEELS_POS}')
        pm.xform(self.cog_null, ws=True, t=COG_HEELS_POS)
        self.log.info(f'ReLocking cog_null translations')
        self.cog_null.t.set(lock=True)

        self._patch_space_switch_parents()

    @try_report
    def _patch_heels_settings(self):
        loc_settings = (
            ('r', 'heel', [0.0, 0.0, 1.732]),
            ('l', 'heel', [0.0, 0.0, 1.732]),
            ('l', 'out', [-0.8427558155153605, 0.0, 0.0]),
            ('l', 'in', [0.111761546723951, 0.0, 0.0]),
            ('r', 'out', [0.8427558155153605, 0.0, 0.0]),
            ('r', 'in', [-0.111761546723951, 0.0, 0.0])
        )
        for side, part, value in loc_settings:
            loc = f'{side}_sole_{part}_pos_offset_loc'
            self.log.info(f'Setting loc: {loc} to value: {value}')
            cmds.xform(loc, ws=False, r=True, t=value)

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
            self._patch_cog_null()
            self._patch_heels_settings()

    @try_report
    def nails_fix(self):
        if self.has_gloves:
            self.log.info('Applying nails fix...')
            for side in ('left', 'right'):
                cmds.setAttr(f'{side}_nails_fix_grp.Weight', 1)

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
        value = self.is_woman
        if 'paola' in self.asset_name:
            value = True
        attr = self.eyelashes_attr

        self.log.info(f'Setting eyelashes to: {value}')
        self.log.info(f'attr: {attr}')
        self.log.info(f'attr2: {attr}')
        pm.addAttr(attr, e=True, dv=value)
        new_dv = pm.addAttr(attr, q=True, dv=value)
        self.log.info(f'new_dv: {new_dv}')
        attr.set(value)

    @try_report
    def set_woman_lips(self):
        self.woman_lips_patch()
        # self.connect_female_attr()

    @try_report
    def check_bake_output(self):
        bake_output_name = f'{self.asset_name}_bake_output'
        members = cmds.sets(bake_output_name, q=True)
        self.log.info(f'{bake_output_name} members:')
        for member in members:
            self.log.info(member)
        # namespace = 'generic02_id1:'
        namespace = ''
        expected_nodes = ['msh_grp', 'generic02|rig_root_grp|rig_compound_grp']
        for node_name in expected_nodes:
            item = f'{namespace}{node_name}'
            if item not in members:
                raise BakeOutputError(f'Expected {item} to be a member of the '
                                      f'{bake_output_name} set.')

    def run(self):

        self.log.info(f'Patching character: {self.asset_name}...')
        if self.asset_name == 'generic02':
            self.log.info('generic02 should not be patched and will be skipped.')
            return

        self.set_eyes()  # Technical Settings
        self.set_teeth()  # Technical Settings

        self.set_eyelashes()  # Technical Settings
        self.set_woman_lips()
        self.set_heels_patch()  # Technical Settings

        self.nails_fix() # Technical Settings

        self.remove_unnecessary_limbs()  # Optim

        actually_cast = self.patch_visibility()
        self.check_casting(actually_cast)  # Quality Check

        self.hide_and_show_rig_grps()  # Animation Settings
        self.set_general_settings()  # Animation Settings

        self.delete_guides_grp()  # Optim
        self.remove_skin_proxies()  # Optim

        self.set_lineup_size()  # Technical Settings

        self.set_casting_conditional_settings()  # Technical Settings

        self.set_asset_specific_settings()  # Technical Settings

        reset_all_assets_controllers_cmds()  # Animation Settings

        self.check_bake_output()

        super().run()
