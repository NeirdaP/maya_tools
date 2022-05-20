from ._model_controller import ModelController
from ._view_controller import ViewController
from smks_core.logging import LOGGER
from smks_core.pipe import kabaret_tools as kbt
from smks_core.rigging import model_loc
from smks_core.utils.maya import decorators
from supa.lib.py_tools.features.neo_pymonk import model


class Controller(ModelController, ViewController):
    def __init__(self):
        super(Controller, self).__init__()

    @property
    def selected_root_loc(self):
        LOGGER.info('self.view.selected_char_name: {}'.format(
            self.view.selected_char_name))
        return model.get_existing_root_loc(self.view.selected_char_name)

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

    def update_chars_combo_box(self):
        """
        Ask the view to trigger chars_combo_box update
        """
        # root_locs = model.get_existing_root_locs()
        # LOGGER.info('root_locs: {}'.format(root_locs))

        char_names = model.get_existing_char_names()
        LOGGER.debug('char_names: {}'.format(char_names))

        self.view.update_chars_combo_box(char_names)

    def draw_char(self):
        """Order the view to draw the current character limb structure."""
        # LOGGER.debug('self.selected_char_instance: {}'.format(
        #     self.selected_char_instance))
        # hierarchy_dict = model.config(self.selected_char_instance)
        graph_dict = self.selected_root_loc.get_graph_dict()
        self.view.draw_char(hierarchy_dict)

    @decorators.undoable
    def create_char(self):
        """
        Ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        asset = self.get_asset()
        char_name = self.get_char_name(asset)
        LOGGER.debug('Creating new char nammed: {}...'.format(char_name))
        # model.create_char(char_name)
        # Character(char_name)
        model.create_char(char_name)

        self.update_chars_combo_box()
        self.draw_char()

    def add_limb(self, limb_name, parent_limb):
        new_limb = model_loc.create_new_model_loc(limb_name)
        self.parent_limb(new_limb, parent_limb)
        self.draw_char()


    def update_char_edit_widget_display(self):
        # self.view.update_char_edit_widget_display(model.chars)
        LOGGER.warning('Cannot update_char_edit_widget_display')
