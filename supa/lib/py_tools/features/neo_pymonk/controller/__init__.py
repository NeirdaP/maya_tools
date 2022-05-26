from ._model_controller import ModelController
from ._view_controller import ViewController
from smks_core.logging import LOGGER
from smks_core.pipe import kabaret_tools as kbt
from smks_core.utils.maya import decorators
from supa.lib.py_tools.features.neo_pymonk import model


class Controller(ModelController, ViewController):
    def __init__(self):
        super(Controller, self).__init__()

        # If any root_loc exists in the scene, automatically display the
        # character in the view.
        if self.existing_root_locs:
            self._update_char_display()

    @property
    def selected_root_loc(self):
        LOGGER.info('self.view.selected_char_name: {}'.format(
            self.view.character_name))
        return model.get_root_loc_from_char_name(self.view.character_name)

    @property
    def current_character(self):
        """
        Return the current character from the scene. There can only be one
        only character in the scene.
        :raises NameError: if no limb_loc of type root were found.
        :raises RuntimeError: if more than one character were found.
        :return: character name
        :rtype: str, unicode
        """
        char_names = model.get_existing_char_names()
        LOGGER.debug('char_names: {}'.format(char_names))
        if not char_names:
            raise NameError('No character could be found in the scene.')
        if len(char_names) > 1:
            raise RuntimeError('Expected only one character, got {}'.format(
                len(char_names)))
        return char_names[0]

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
        self.view.update_character_label(self.current_character)

    def draw_char(self):
        """Order the view to draw the current character limb structure."""
        # LOGGER.debug('self.selected_char_instance: {}'.format(
        #     self.selected_char_instance))
        # hierarchy_dict = model.config(self.selected_char_instance)
        graph_dict = self.selected_root_loc.get_graph_dict()
        self.view.draw_char(graph_dict)

    def _update_char_display(self):
        self.update_character_label()
        self.draw_char()

    def _get_user_name_input(self):
        asset_name = self.get_asset()

        try:
            char_name = self.current_character
        except Exception as e:
            LOGGER.info(str(e))
            char_name = None
            pass
        pre_filled_name = char_name if char_name else asset_name
        return self.get_char_name(pre_filled_name)

    @decorators.undoable
    def create_char(self):
        """
        Check if not character root loc already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        root_locs = self.existing_root_locs
        if root_locs:
            raise RuntimeError('Only one character can be created per Scene. '
                               'Please rename existing character \'{}\' or '
                               'delete '
                               'it before creating a new one.'.format(
                root_locs))

        model.create_char(self._get_user_name_input())

        self._update_char_display()

    def rename_char(self):
        """
        Rename existing character by setting a new name in the
        'character_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        root_locs = self.existing_root_locs
        if not root_locs:
            raise RuntimeError('No character root loc in the scene.')
        if len(root_locs) > 1:
            raise RuntimeError('Only one character can be created per Scene. '
                               'Found {}.'.format(len(root_locs)))
        root_loc = root_locs[0]
        root_loc.character_name.set(self._get_user_name_input())
        self._update_char_display()

    def add_limb(self, limb_name, parent_limb):
        new_limb = limb_loc.create_new_limb_loc(limb_name)
        self.parent_limb(new_limb, parent_limb)
        self.draw_char()

    def update_char_edit_widget_display(self):
        # self.view.update_char_edit_widget_display(model.chars)
        LOGGER.warning('Cannot update_char_edit_widget_display')
