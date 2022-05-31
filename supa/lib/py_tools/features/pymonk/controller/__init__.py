from ._model_controller import ModelController
from ._view_controller import ViewController
from smks_core.logging import LOGGER
from smks_core.pipe import kabaret_tools as kbt
from smks_core.utils.maya import decorators
from supa.lib.py_tools.features.pymonk import model
from supa.lib.py_tools.features.pymonk.model.limbs.limb import limb_builder
from supa.lib.py_tools.features.pymonk.view.limb_type_dialog import \
    LimbTypeDialog



class Controller(ModelController, ViewController):
    def __init__(self):
        super(Controller, self).__init__()

        # If any root_loc exists in the scene, automatically display the
        # character in the view.
        self._character_name = None
        if self.existing_root_loc:
            self._update_char_display()

    @property
    def root_loc(self):
        LOGGER.info('self.view.selected_char_name: {}'.format(
            self.view.character_name))
        return self.get_existing_root_loc()

    @property
    def character_name(self):
        """
        Return the current character from the scene. There can only be one
        only character in the scene.
        :raises NameError: if no limb_loc of type root were found.
        :raises RuntimeError: if more than one character were found.
        :return: character name
        :rtype: str, unicode
        """
        return self._character_name
        # character_name = self.get_character_name()
        # LOGGER.debug('character_name: {}'.format(character_name))
        # return character_name

    def _update_character_name(self, character_name):
        LOGGER.info('Updating self._character_name for {}...'.format(
            character_name))
        self._character_name = character_name

    @staticmethod
    def get_asset():
        """
        Get asset name from current Maya Kabaret Scene
        """
        current_task = kbt.get_current_task()
        LOGGER.info('current_task: {}'.format(current_task))
        asset_instance = kbt.get_asset_from_task(current_task)
        LOGGER.info('asset_instance: {}'.format(asset_instance))
        asset_name = kbt.get_asset_name(asset_instance)
        LOGGER.info('asset_name: {}'.format(asset_name))
        return asset_name
        # return path_tools.get_scene_info('asset')

    def update_character_label(self):
        """
        Ask the view to trigger chars_combo_box update
        """
        self.view.update_character_label(self.character_name)

    def draw_char(self):
        """Order the view to draw the current character limb structure."""
        # LOGGER.debug('self.selected_char_instance: {}'.format(
        #     self.selected_char_instance))
        graph_dict = self.root_loc.get_graph_dict()
        self.view.draw_char(graph_dict)

    def _update_char_display(self):
        self.update_character_label()
        self.draw_char()

    def _get_user_name_input(self):
        asset_name = self.get_asset()

        try:
            char_name = self.character_name
        except Exception as e:
            LOGGER.info(str(e))
            char_name = None
            pass
        pre_filled_name = char_name if char_name else asset_name
        return self.get_char_name(pre_filled_name)

    def _get_user_limb_type(self):
        self.limb_type_dialog = LimbTypeDialog(self.limb_types)
        limb_type_index = self.limb_type_dialog.exec_()
        LOGGER.info('limb_type_index: {}'.format(limb_type_index))
        limb_type = self.limb_types[limb_type_index]
        LOGGER.info('user limb_type: {}'.format(limb_type))
        return limb_type

    @decorators.undoable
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

        self._create_character(self._get_user_name_input())
        self._character = self.get_character_name()
        LOGGER.debug('self._character: {}'.format(self._character))
        self._update_char_display()
        return self.character_name

    #  __             __        __  ___  ___  __
    # /  ` |__|  /\  |__)  /\  /  `  |  |__  |__)
    # \__, |  | /~~\ |  \ /~~\ \__,  |  |___ |  \
    def rename_character(self):
        """
        Rename existing character by setting a new name in the
        'character_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        self.root_loc.character_name.set(self._get_user_name_input())
        self._update_character_name(self.get_character_name())
        self._update_char_display()

    def apply_preset(self):
        """
        Apply a character preset to the character like biped, quadruped
        insect or arachnid.
        """
        preset = None
        if not preset:
            raise NotImplementedError('Please implement first.')
        self.root.apply_preset(preset)

    def create_guides(self):
        """
        Create guide for evey limb of the character
        """
        self.root.create_guides()

    def build_rig(self):
        """
        Build the rig for every limb of the character
        """
        self.root.build_rig()

    def unbuild_rig(self):
        """
        Unbuild the rig for every limb of the character
        """
        self.root.unbuild_rig()

    #               __   __
    # |    |  |\/| |__) /__`
    # |___ |  |  | |__) .__/
    def reparent_limb(self, limb, parent_limb):
        self.parent_limb(limb, parent_limb)
        self.draw_char()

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

    def create_limb_guide(self, limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.build_guides()

    def rebuild_limb_guide(self, limb):
        """
        Rebuild given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.unbuild_guides()

    def build_limb(self, limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.build()

    def delete_guide(self, limb):
        """
        Delete given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.delete_limb_guide()

    def unbuild_limb(self, limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.unbuild()

    def rebuild_limb(self, limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.rebuild()

    def mirror_limb(self, limb):
        """
        Create given limb's guide
        :param limb: limb loc
        :type limb: LimbLoc
        """
        limb.mirror_limb()

    def update_char_edit_widget_display(self):
        LOGGER.warning('Cannot update_char_edit_widget_display')
