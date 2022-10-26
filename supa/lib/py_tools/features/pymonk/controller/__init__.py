# from smks_core.rigging.pymonk import LimbLocController
from smks_core.rigging.pymonk import LimbController
from smks_core.rigging.pymonk.builder.guide import ExistingGuidesError
from ._view_controller import ViewController
from ._view_controller import ConfirmDialog
from smks_core.logging import LOGGER
from smks_core.pipe import kabaret_tools as kbt
from smks_core.utils.maya.decorators import undoable
from supa.lib.py_tools.features.pymonk.view.limb_type_dialog import \
    LimbTypeDialog
from supa.lib.py_tools.qt.decorators import notify_user
from smks_core.utils.python.properties import model_property
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME


class Controller(LimbController, ViewController):
    def __init__(self, model, view):
        super(Controller, self).__init__()
        self._model = model
        self._view = view

        self.view.set_controller(self)
        self.show_view()

        # If any root_loc exists in the scene, automatically display the
        # character in the view.
        if self.root_loc:
            self._update_char_display()

    ui_side = model_property('ui_side', 'center')
    ui_naming_convention_name = model_property(
        'ui_naming_convention_name', DEFAULT_NAMING_CONVENTION_NAME)

    @property
    def model(self):
        return self._model

    @staticmethod
    def get_asset():
        """
        Get asset name from current Maya Kabaret Scene
        """
        try:
            current_task = kbt.get_current_task()
            LOGGER.info('current_task: {}'.format(current_task))
            asset_instance = kbt.get_asset_from_task(current_task)
            LOGGER.info('asset_instance: {}'.format(asset_instance))
            asset_name = kbt.get_asset_name(asset_instance)
            LOGGER.info('asset_name: {}'.format(asset_name))
            return asset_name
        except AttributeError as e:
            LOGGER.warning('Unable to get asset name because: {}'.format(e))
            LOGGER.warning('Returning empty string.')
            return ''
        # return path_tools.get_scene_info('asset')

    def draw_char(self):
        """Order the view to draw the current character limb structure."""
        # LOGGER.debug('self.selected_char_instance: {}'.format(
        #     self.selected_char_instance))
        graph_dict = self.root_loc.get_graph_dict()
        self.view.draw_char(graph_dict)

    def _update_char_display(self):
        """
        Update both the character label and the graph to display the latest
        state of the character.
        """
        self.update_character_label()
        self.draw_char()

    def _get_user_name_input(self):
        """
        Get character name from the scene, and query it from user if None
        :return: existing or asset_name
        :rtype: str
        """
        try:
            asset_name = self.asset_name
        except Exception as e:
            LOGGER.info(str(e))
            asset_name = None
            pass
        pre_filled_name = asset_name if asset_name else self.get_asset()
        return self.get_asset_name(pre_filled_name)

    def _get_user_limb_type(self):
        """
        Query a limb type from user
        :return: limb type name
        :rtype: str
        """
        self.limb_type_dialog = LimbTypeDialog(self.limb_types)
        limb_type_index = self.limb_type_dialog.exec_()
        LOGGER.info('limb_type_index: {}'.format(limb_type_index))
        limb_type = self.limb_types[limb_type_index]
        LOGGER.info('user limb_type: {}'.format(limb_type))
        return limb_type

    #  __             __        __  ___  ___  __
    # /  ` |__|  /\  |__)  /\  /  `  |  |__  |__)
    # \__, |  | /~~\ |  \ /~~\ \__,  |  |___ |  \
    @undoable
    @notify_user
    def create_character(self):
        """
        Check if not character root loc already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        # root_locs = self.existing_root_locs
        # if root_locs:
        #     raise RuntimeError('Only one character can be created per Scene. '
        #                        'Please rename existing character \'{}\' or '
        #                        'delete '
        #                        'it before creating a new one.'.format(
        #         root_locs))

        # self._create_character(self._get_user_name_input())
        # self._character = self.get_character_name()
        LOGGER.info('self.ui_side: {} ({})'.format(
            self.ui_side, type(self.ui_side)))
        root_limb = self.get_limb(
            limb_type='root',
            limb_side=self.ui_side,
            limb_loc=None,
            asset_name=self._get_user_name_input(),
            naming_convention_name=self.ui_naming_convention_name,
        )

        LOGGER.debug('root_limb: {}'.format(root_limb))
        LOGGER.debug('self.asset_name: {}'.format(self.asset_name))

        self._update_char_display()
        return self.asset_name

    def rename_character(self):
        """
        Rename existing character by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        self.root_loc.asset_name.set(self._get_user_name_input())
        # self._update_character_name(self.get_character_name())
        self._update_char_display()

    def apply_preset(self):
        """
        Apply a character preset to the character like biped, quadruped
        insect or arachnid.
        """
        preset = None
        if not preset:
            raise NotImplementedError('Please implement first.')
        self.root_loc.apply_preset(preset)

    @undoable
    @notify_user
    def create_or_rebuild_limb_guides(self, limb_loc):
        """
        Create given limb's guide
        :param limb_loc: limb loc
        :type limb_loc: LimbLoc
        """
        try:
            self.create_limb_guides(limb_loc)
        except ExistingGuidesError as e:
            print('test')
            # If an ExistingGuidesError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(
                '{}.\nWould you like to rebuild them?'.format(e))
            if dialog.exec_():
                # If yes, run create function again in rebuild mode
                self.create_limb_guides(limb_loc, rebuild=True)
            else:
                # Otherwise, raise the error
                raise e

    def create_or_rebuild_character_guides(self):
        """
        Create or rebuild character guides
        :param limb_loc: limb loc
        :type limb_loc: LimbLoc
        """
        try:
            self.create_character_guides(self.root_loc)
        except ExistingGuidesError as e:
            print('test')
            # If an ExistingGuidesError occurs, ask user if rebuild is wanted
            dialog = ConfirmDialog(
                '{}.\nWould you like to rebuild them?'.format(e))
            if dialog.exec_():
                # If yes, run create function again in rebuild mode
                self.create_character_guides(self.root_loc, rebuild=True)
            else:
                # Otherwise, raise the error
                raise e

    def build_rig(self):
        """
        Build the rig for every limb of the character
        """
        self.root_loc.build_rig()

    def unbuild_rig(self):
        """
        Unbuild the rig for every limb of the character
        """
        self.root_loc.unbuild_rig()

    #               __   __
    # |    |  |\/| |__) /__`
    # |___ |  |  | |__) .__/
    def reparent_limb(self, limb, parent_limb):
        self.parent_limb(limb, parent_limb)
        self.draw_char()

    @undoable
    @notify_user
    def add_child_limb(self, limb):
        self.check_limb_loc(limb)
        LOGGER.info('Getting user limb type...')
        child_type = self._get_user_limb_type()
        LOGGER.info('child type: {}'.format(child_type))
        new_limb = self.create_new_limb_loc(child_type)
        LOGGER.info('new_limb: {}'.format(new_limb))
        self.check_limb_loc(new_limb)
        new_limb.setParent(limb)
        self.draw_char()

    @staticmethod
    def rebuild_limb_guide(limb):
        """
        Rebuild given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.unbuild_guides()

    @staticmethod
    def build_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.build()

    @staticmethod
    def delete_guide(limb):
        """
        Delete given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.delete_limb_guide()

    @staticmethod
    def unbuild_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.unbuild()

    @staticmethod
    def rebuild_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.rebuild()

    @staticmethod
    def mirror_limb(limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.mirror_limb()

    @staticmethod
    def update_char_edit_widget_display():
        LOGGER.warning('Cannot update_char_edit_widget_display')
        raise NotImplementedError('Cannot update_char_edit_widget_display')
