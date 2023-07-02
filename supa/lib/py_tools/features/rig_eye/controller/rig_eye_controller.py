from smks_core.logging import LOGGER, SPACE, Indent

from smks_core.utils.maya import display
from smks_core.utils.maya import selection
from smks_core.utils.maya import uis
from smks_core.utils.maya import xforms
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingGuidesError, ExistingModError
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.builders.eye.eye_builder_exceptions \
    import EyeLocSelectionError

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.features.pymonk.controller.pymonk_base_controller \
    import PymonkBaseController
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import \
    ConfirmDialog


class RigEyeController(PymonkBaseController):
    """
    Class that deals with User's actions in the view, and updates the UI
    model and the Maya scene accordingly
     (the model)
    """
    def __init__(self, model, view):
        super(RigEyeController, self).__init__(model, view)
        # self.model.print_model()

    @property
    def selected_eye_locs(self):
        # selected_eye_locs = get_selected_eye_locs()
        # selected_eye_loc = get_selected_limb_locs()
        selected_eye_locs = \
            self.limb_loc_controller.get_selected_limb_locs_of_type('eye')
        if not selected_eye_locs:
            raise EyeLocSelectionError('Select at least one Eye Locator first.')
        return selected_eye_locs

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _init_radius(self):
        """
        set radius
        """
        if self.center_item and self.tip_item:
            LOGGER.debug(
                "Getting radius and axis from center and tip items...")
            self.radius = xforms.get_distance_between_items(
                self.center_item, self.tip_item)
        else:
            self.radius = self.default_radius
        LOGGER.debug('{}self.radius: {}'.format(SPACE, self.radius))

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_center(self, center_item):
        LOGGER.info('Setting self.center_item to: {} ({})'.format(
            center_item, type(center_item)))
        self.center_item = center_item
        LOGGER.info('self.center_item to: {} ({})'.format(
            self.center_item, type(self.center_item)))

    def set_tip(self, tip_item):
        self.tip_item = tip_item

    @notify_user
    def set_items(self, checked):
        if checked:
            self.center_item = self.maya_controller.selected_transforms[0]
            self.tip_item = self.maya_controller.selected_transforms[1]
            self.view.set_items()

    def set_controller(self):
        self.view_controller.view.set_controller(self)

    def show_view(self):
        self.view_controller.show_view()

    def set_side(self, side):
        if self.center_item and self.tip_item:
            LOGGER.info("Using center and tip item's side by default...")
            LOGGER.debug('self.ui_naming_convention: {}'.format(
                self.naming_convention_controller.ui_naming_convention))
            center_side = \
                self.naming_convention_controller.ui_naming_convention.get_side(
                    self.center_item)
            tip_side = self.naming_convention_controller.ui_naming_convention\
                .get_side(self.tip_item)
            if center_side != tip_side:
                raise RuntimeError(
                    'Center and tip items have different sides ("{}", "{}"").'
                    .format(center_side, tip_side))
            self.ui_side = center_side
        else:
            self.ui_side = side if side else None

    # def get_name(self, core_name, item_type, side=None):
    #     """
    #     Common method to get any new created item's name according to defined
    #     naming convention.
    #     """
    #     return self._get_name_from_convention(
    #         self.ui_naming_convention, core_name, item_type, side=side)

    def get_eye_loc_name(self, indent=0):
        """
        Common method to get any new created item's name according to selected
        naming convention.
        """
        ind = Indent(indent)
        LOGGER.info('Getting eye_loc name...')
        LOGGER.info('{}self.selected_side: {}'.format(ind.nt(1), self.ui_side))
        LOGGER.info('{}self.selected_naming_convention: {}'.format(
            ind.nt(1), self.naming_convention_controller.ui_naming_convention))
        eye_loc_name = \
            self.naming_convention_controller._get_name_from_convention(
                self.naming_convention_controller.ui_naming_convention, 'eye',
                'locator', side=self.ui_side)
        LOGGER.info('{}Returning name: {}'.format(ind.nt(2), eye_loc_name))
        return eye_loc_name

    # def _init_limb(self, indent=0):
    #     """
    #     Set values that only controller can acces (such as view properties)
    #     in newly created eye locator.
    #     :return: None
    #     :rtype: Nonetype
    #     """
    #     ind = Indent(indent)
    #     LOGGER.debug('{}Initializing eye_loc model...'.format(ind.nt()))
    #
    #     # self.eye_loc.set_value('naming_convention', self.naming_convention)
    #     self.ui_naming_convention_name = DEFAULT_NAMING_CONVENTION_NAME
    #     LOGGER.info('self.ui_naming_convention_name: {} ({})'.format(
    #         self.ui_naming_convention_name, type(
    #             self.ui_naming_convention_name)))
    #     # self.check_naming_convention()
    #     LOGGER.info('self.ui_naming_convention: {}'.format(
    #         self.ui_naming_convention))
    #     self.set_center(self.center_item)
    #     self.set_tip(self.tip_item)
    #     self.set_side(self.ui_side)
    #     self._init_primary_axis()
    #     self._init_abs_primary_axis()
    #     self._init_secondary_axis()
    #     self._init_radius()

    # @undoable
    # def create_eye_limb(self, indent=0):
    #     """
    #     Create a new EyeModelLoc that holds a new model and initialize it
    #     """
    #     # limb_controller = LimbController()
    #     LOGGER.info('self.ui_side: {} ({})'.format(
    #         self.ui_side, type(self.ui_side)))
    #     eye_limb = get_limb(
    #         limb_type='eye',
    #         limb_side=self.ui_side,
    #         naming_convention_name=self.ui_naming_convention_name,
    #         pymel_limb=None,
    #     )
    #     # eye_limb_loc = self.limb_loc_controller.get_limb_loc(
    #     #     'eye', side=self.side, naming_convention=self.naming_convention)
    #     # eye_limb = Eye()
    #     # eye_limb.set_limb_loc(eye_limb_loc)
    #     return eye_limb
    #
    # @undoable
    # def create_eye_meshes(self, indent=0):
    #     """
    #     Run the entire eye setup procedure based on user queried features.
    #     """
    #     ind = Indent(indent)
    #     for eye_loc in self.selected_eye_locs:
    #         LOGGER.info('Using {} as self.eye_loc...'.format(eye_loc))
    #         self.eye_loc = eye_loc
    #         LOGGER.info('{}self.eye_loc: {}'.format(ind.nt(1), self.eye_loc))
    #
    #         LOGGER.debug(
    #             '{}Initializing eye_loc_hierarchy...'.format(ind.nt()))
    #         self.core.initialize_eye_loc_hierarchy()
    #
    #         for part in self.buildable_parts:
    #             part.create_msh()
    #
    #         # import logging
    #         # LOGGER.setLevel(logging.DEBUG)
    #
    #         LOGGER.debug('{}Setting UVs...'.format(ind.nt(2)))
    #         parts_to_map = [
    #             part.system_msh.faces for part in self.buildable_parts
    #             if part.system_msh]
    #         LOGGER.info('{}parts_to_map:'.format(ind.nt(3)))
    #         for part in parts_to_map:
    #             LOGGER.info('{}- {}'.format(ind.nt(4), part))
    #         uvs.layout_uvs(parts_to_map)
    #         # LOGGER.setLevel(logging.INFO)
    #
    #         # self.update_core_model()
    #
    #         LOGGER.debug(
    #             '{}center_item: {}'.format(ind.nt(2), self.center_item))
    #         if self.center_item:
    #             LOGGER.debug(
    #                 '{}Placing eye_loc on Center Item...'.format(ind.nt(3)))
    #             self.core.place_eye_loc()
    #
    #         LOGGER.debug('{}Selecting core...'.format(ind.nt(2)))
    #         self.core.select()
    #         # pprint.pprint(self.model.__dict__)
    #         LOGGER.info('Done creating msh.')
    #
    # @undoable
    # def create_rig(self):
    #     """
    #     Run the entire eye setup procedure based on user queried features.
    #     """
    #     for eye_loc in self.selected_eye_locs:
    #         # self._set_current_eye_loc(eye_loc)
    #         # self.set_current_model_from_loc(eye_loc)
    #         self.eye_loc = eye_loc
    #         # self.check_naming_convention()
    #         for part in self.buildable_parts:
    #             part.create_rig()
    #
    #         for part in self.buildable_parts:
    #             part.add_ffd()
    #         LOGGER.info('Done creating rig.')
    #
    # def check_mshs(self):
    #     LOGGER.debug('mshs: {}'.format(self.mshs))
    #     if not self.mshs:
    #         raise NoEyeMeshesError(
    #             'Eye Locator \' {} \' has no geometries yet.\n'
    #             'Please Create Eye Meshes first.'.format(self.eye_loc))
    #
    # def check_referenced_mshs(self):
    #     LOGGER.debug('mshs:')
    #     referenced = []
    #     for _ in self.mshs:
    #         LOGGER.debug('{}- {}'.format(SPACE, _))
    #         referenced.append(references.node_is_referenced(_))
    #         if referenced[-1]:
    #             LOGGER.warning('msh {} is a referenced node.'.format(_))
    #
    #     LOGGER.info('referenced: {}'.format(referenced))
    #     if any(referenced):
    #         raise ReferencedGeometryError(
    #             'The geometries of \' {} \' are referenced in this scene.\n'
    #             'Please always edit UVs from a non referenced scene '
    #             '(Mod scene).'.format(self.eye_loc))

    @undoable
    @notify_user
    def create_eye(self):
        """
        Function to easily create an eye with minimum technical considerations.
        This function automatically asks User for an asset_name and creates a
        root_limb if None already exist in the scene.
        :return:
        :rtype:
        """
        side = self.ui_side
        if not self.root_pymel_limb:
            self.create_asset()

        LOGGER.info('Creating {} eye...'.format(side))
        child_limb_type = PymonkEnum.EYE
        child_limb_settings = self.asset_controller.get_limb_settings(
            child_limb_type)
        child_limb_settings.set_side(side)
        eye_pymel_limb = self.asset_controller.add_child_limb_of_type(
            self.root_pymel_limb,
            child_limb_settings=child_limb_settings,
            position=None)
        try:
            self.build_asset_guides()
        except ExistingGuidesError as e:
            # If an ExistingModError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
            if dialog.exec_():
                # If yes, delete guides then run create function
                self.delete_target_limbs_guides()
                self.build_asset_guides()
            else:
                # Otherwise, raise the error
                raise e
        try:
            self.build_asset_mod()
        except ExistingModError as e:
            # If an ExistingModError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
            if dialog.exec_():
                # If yes, delete guides then run create function
                self.delete_limb_mod()
                self.build_asset_mod()
            else:
                # Otherwise, raise the error
                raise e

        visibility_settings = ((AttributesEnum.SYSTEM_GRP, True),
                               (AttributesEnum.GUIDE_HELPERS_GRP, False),
                               (AttributesEnum.GUIDE_JOINTS_GRP, False))
        for attr_name, visibility_value in visibility_settings:
            group = self.root_pymel_limb.get_connected_element(attr_name)
            group.visibility.set(visibility_value)

        frame_guide = self.root_pymel_limb.get_connected_elements(
            AttributesEnum.GUIDES)[0]
        frame_guide.getShape().visibility.set(False)

        LOGGER.info(f'Created new {eye_pymel_limb}')
        return eye_pymel_limb

    def create_eye_guide(self):
        pass

    @undoable
    @notify_user
    def toggle_edit_uvs_button_state(self):
        for eye_loc in self.selected_eye_locs:
            self.eye_loc = eye_loc
            self.check_mshs()
            self.check_referenced_mshs()
            for part in self.buildable_parts:
                part.edit_uvs()
            self.edit_uvs()

    @undoable
    @notify_user
    def edit_uvs(self):
        LOGGER.debug('uv_mshs:')
        for _ in self.uv_mshs:
            LOGGER.debug('{}- {}'.format(SPACE, _))

        display.focus(self.uv_mshs)
        uis.uv_editor()
        selection.select_items(self.uv_mshs)

    @undoable
    @notify_user
    def update_uvs(self):
        """
        sampleSpace is set to component based by default
        transfer_uvs is set to single UV set by default
        delete history (after uv transfert) is set to True by default
        """
        LOGGER.debug('uv_mshs:')
        for _ in self.uv_mshs:
            LOGGER.debug('{}- {}'.format(SPACE, _))

        for part in self.buildable_parts:
            LOGGER.info('self.global_setup_grp (after set model): {}'.format(
                self.global_setup_grp))
            part.update_uvs()

        for part in self.buildable_parts:
            part.delete_uv_msh()

        display.focus(self.mshs)
        uis.uv_editor()
        selection.select_items(self.mshs)
