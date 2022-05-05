# Absolute dependencies
from smks_core.logging import LOGGER, SPACE
import pprint
import copy
from supa.lib.py_tools.qt import decorators
# from smks_core.pipe import path_tools
from smks_core.pipe import kabaret_tools as kbt

# Relative dependencies
from . import view
from .view_bank import dialogs
from .model_bank import exceptions
from .model_bank import presets as model_presets
from .char_controller import CharController
from .model_bank.char_config import CharConfig


class Controller(CharController):
    """Controller Class."""

    COLOR_DICT = {
        'orange': (230, 100, 0),
        'green': (0, 230, 100),
        'blue': (0, 100, 230),
    }

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    @staticmethod
    def get_asset():
        current_task = kbt.get_current_task()
        asset_instance = kbt.get_asset_from_task(current_task)
        return kbt.get_asset_name(asset_instance)
        # return path_tools.get_scene_info('asset')

    def __init__(self, model):
        """Create a new Automonk Controller instance."""
        LOGGER.debug(model)
        super(Controller, self).__init__()

        # Widgets
        self.model = model
        self.view = view.View(self)

    #  __   ___  __   __   __       ___  __   __   __
    # |  \ |__  /  ` /  \ |__)  /\   |  /  \ |__) /__`
    # |__/ |___ \__, \__/ |  \ /~~\  |  \__/ |  \ .__/
    #
    # def notify_user(func):
    #     """Decorator that allows user notification for any raise exception."""
    #     def inner(*args, **kwargs):
    #         LOGGER.debug(
    #             "Applying 'notify_user' decorator to func: {}...".format(
    #                 func.__name__))
    #         try:
    #             func(*args, **kwargs)
    #         except Exception as e:
    #             LOGGER.debug('An Exception occured!')
    #             LOGGER.error(traceback.format_exc())

    #             error_dialog = dialogs.ErrorDialog(str(e))
    #             error_dialog.exec_()
    #     inner.__name__ = func.__name__
    #     inner.__doc__ = func.__doc__
    #     return inner

    def smart_print(func):
        """Decorator that prints given informations in a nice way."""
        def inner(*args, **kwargs):
            hard_balise = '*' * 80
            soft_balise = '-' * 80
            LOGGER.debug(
                "Applying 'smart_print' decorator to func: {}...".format(
                    func.__name__))
            print('{}\nSmart Print:\n{}'.format(hard_balise, soft_balise))
            pprint.pprint(func(*args, **kwargs))
            print('\n'.format(hard_balise))
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def selected_char_name(self):
        return self.view.selected_char_name

    @property
    def selected_char_instance(self):
        return self.model.get_selected_char_instance(
            self.selected_char_name)

    @property
    def selected_limb_instances(self):
        return self.view.get_selected_limb_instances()

    @property
    def selected_limb_instance(self):
        return self.selected_limb_instances[-1]

    @property
    def new_limb_type(self):
        return self.view.selected_limb_type

    #         ___                ___ ___       __   __   __
    # \  / | |__  |  |     |\/| |__   |  |__| /  \ |  \ /__`
    #  \/  | |___ |/\|     |  | |___  |  |  | \__/ |__/ .__/
    #
        #  __   __              ___  ___
        # |__) |__) | \  /  /\   |  |__
        # |    |  \ |  \/  /~~\  |  |___
    def _apply_graph_config(self, config_dict):
        self.view.apply_graph_config(config_dict)

    def _init_view(self):
        LOGGER.debug('initializing presets...')
        presets = self.model.presets
        presets.append('none')
        self.view.init_presets(presets)
        self.view.init_limb_types(self.model.limb_types)
        self.view.init_selected_limb_buttons()

        #  __        __          __
        # |__) |  | |__) |    | /  `
        # |    \__/ |__) |___ | \__,
    @decorators.notify_user
    def fire_view(self):
        self.view.show()
        self._init_view()

    @decorators.notify_user
    def apply_preset(self, preset):
        warning_dialog = dialogs.ConfirmDialog(
            "You are about to apply the '{}' preset.\nEvery modification you "
            "made on the limbs will be lost.\n\nDo you still want to continue?"
            .format(preset))
        if warning_dialog.exec_():
            LOGGER.debug("Applying preset '{}'...".format(preset))

            LOGGER.debug("{}Applying Hierarchy Config...".format(SPACE))
            preset_hierarchy_config = self.model.get_preset_config(preset)
            LOGGER.debug('{}preset_hierarchy_config: {}'.format(
                SPACE * 2, preset_hierarchy_config))
            if not preset_hierarchy_config:
                raise exceptions.ConfigError(
                    "Preset '{}' returned an empty hierarchy config dict."
                    .format(preset))
            if not isinstance(preset_hierarchy_config, CharConfig):
                raise TypeError('Expected CharConfig type, got {}'.format(
                    type(preset_hierarchy_config)))
            self._apply_hierarchy_config(preset_hierarchy_config)

            LOGGER.debug("{}Applying Graph Config...".format(SPACE))
            preset_graph_config = self.view.get_preset_config(preset)
            LOGGER.debug('{}preset_graph_config: {}'.format(
                SPACE * 2, preset_graph_config))
            if not preset_graph_config:
                raise exceptions.ConfigError(
                    "Preset '{}' returned an empty graph config dict."
                    .format(preset))
            self._apply_graph_config(preset_graph_config)

    @decorators.notify_user
    def apply_default_hierarchy_config(self):
        default_config = copy.deepcopy(model_presets.DEFAULT_HIERARCHY_CONFIG)
        LOGGER.debug('default_config: {}'.format(default_config))
        self._apply_hierarchy_config(default_config)

    #       __   __   ___                ___ ___       __   __   __
    # |\/| /  \ |  \ |__  |        |\/| |__   |  |__| /  \ |  \ /__`
    # |  | \__/ |__/ |___ |___     |  | |___  |  |  | \__/ |__/ .__/
    #
        #  __   __              ___  ___
        # |__) |__) | \  /  /\   |  |__
        # |    |  \ |  \/  /~~\  |  |___
    def _apply_hierarchy_config(self, hierarchy_config):
        self.model.apply_hierarchy_config(
            self.selected_char_instance, hierarchy_config)
        LOGGER.debug("{}Updating Character Graph...".format(SPACE))
        self.draw_char()

        #  __        __          __
        # |__) |  | |__) |    | /  `
        # |    \__/ |__) |___ | \__,
    def get_limb_parent(self, limb_instance):
        return self.model.get_limb_parent(limb_instance)

    def get_limb_color(self, limb_instance):
        return self.model.get_limb_color(limb_instance)

    def get_limb_name(self, limb_instance):
        limb_name = self.model.get_limb_name(limb_instance)
        LOGGER.debug('Returning {} limb_name: {}'.format(
            limb_instance, limb_name))
        return limb_name

    def get_limb_segments(self, limb_instance):
        return self.model.get_limb_segments(limb_instance)

    def get_limb_children(self, limb_instance):
        return self.model.get_limb_children(limb_instance)

    # # @decorators.notify_user
    # def update_chars(self):
    #     self.view.update_new_limb_type_combo_box()

    # # @decorators.notify_user
    # def get_char_instance(self, char_name):
    #     return self.model.chars_instances.get(char_name)

    @decorators.notify_user
    def set_current_limbs(self, selected_limbs):
        limbs_dict = {}
        for selected_limb in selected_limbs:
            limb_dict = {}
            limb_dict['side'] = selected_limb.side
            limb_dict['increment'] = selected_limb.increment
            limb_dict['segments'] = selected_limb.segments
            limb_dict['children'] = len(selected_limb.children)
            limb_dict['global_index'] = selected_limb.global_index

            limbs_dict[selected_limb] = limb_dict
        self.view.set_current_limbs(selected_limbs, limbs_dict)

    @decorators.notify_user
    def set_limb_type(self, _type):
        """Set Limb segments Value."""
        self.model.set_limb_type()

    # @decorators.notify_user
    # def check_limb_type(self, limb_type):
    #     """Ask model is provided limb_type is valid."""
    #     self.model.check_limb_type(limb_type)

    @decorators.notify_user
    def parent_limbs(self):
        """Parent every selected limb as children of the last selected limb."""
        if len(self.selected_limb_instances) < 2:
            raise exceptions.LimbSelectionError(
                'Please Select at least two limbs to reparent.')
        self.model.parent_limbs(
            child_limbs=self.selected_limb_instances[:-1],
            parent_limb=self.selected_limb_instances[-1])
        self.draw_char()

    # View callbacks ----------------------------------------------------------
    @decorators.notify_user
    def update_chars_combo_box(self):
        LOGGER.debug('self.model.chars: {}'.format(self.model.chars))
        self.view.update_chars_combo_box(self.model.chars)

    @decorators.notify_user
    def create_char(self):
        """
        Ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        asset = self.get_asset()
        name_dialog = dialogs.NameInputDialog(name=asset, parent=self.view)
        if name_dialog.exec_():
            char_name = name_dialog.textValue()
            LOGGER.debug('Creating new char nammed: {}...'.format(char_name))
            self.model.create_char(char_name)
            self.update_chars_combo_box()
            self.draw_char()

    @decorators.notify_user
    def draw_char(self):
        """Order the view to draw the current character limb structure."""
        LOGGER.debug('self.selected_char_instance: {}'.format(
            self.selected_char_instance))
        hierarchy_dict = self.model.config(self.selected_char_instance)
        self.view.draw_char(hierarchy_dict)

    @decorators.notify_user
    def add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        if not self.selected_limb_instances:
            raise exceptions.LimbSelectionError(
                'No Limb selected!\n\nPlease select a parent limb first.')
        LOGGER.debug('self.selected_limb_instance: {}'.format(
            self.selected_limb_instance))
        self.model.add_limb(self.selected_limb_instance, self.new_limb_type)
        self.draw_char()

    @smart_print
    def print_char_dict(self):
        """Print Character's config Dict"""
        return self.model.config(self.selected_char_instance)

    @smart_print
    def print_selected_limbs(self):
        """Print selected limb instances."""
        return self.selected_limb_instances

    @decorators.notify_user
    def update_char_edit_widget_display(self):
        self.view.update_char_edit_widget_display(self.model.chars)

    def get_position_dict(self):
        """Return a dict containing each limb's 2D position."""
        raw_dict = copy.deepcopy(self.view.nodes_position)
        position_dict = {}
        for limb_instance, position in raw_dict.iteritems():
            print('{}limb_instance: {}'.format(SPACE, limb_instance))
            limb_name = limb_instance.name
            print('{}limb_name: {}'.format(SPACE * 2, limb_name))
            print('{}position: {}'.format(SPACE * 2, position))
            if len(position) > 2:
                raise IndexError(
                    'More than 2 coordinates value have been found for {}'
                    .format(limb_instance.name))
            position_dict[limb_name] = position

        print('{}\nposition_dict:'.format('-' * 80))
        pprint.pprint(position_dict)
        print('-' * 80)
        return position_dict

    def get_size_dict(self):
        """Return a dict containing each limb's 2D size."""
        raw_dict = copy.deepcopy(self.view.nodes_position)
        position_dict = {}
        for limb_instance, position in raw_dict.iteritems():
            print('{}limb_instance: {}'.format(SPACE, limb_instance))
            limb_name = limb_instance.name
            print('{}limb_name: {}'.format(SPACE * 2, limb_name))
            print('{}position: {}'.format(SPACE * 2, position))
            if len(position) > 2:
                raise IndexError(
                    'More than 2 coordinates value have been found for {}'
                    .format(limb_instance.name))
            position_dict[limb_name] = position

        print('{}\nposition_dict:'.format('-' * 80))
        pprint.pprint(position_dict)
        print('-' * 80)
        return position_dict

    @decorators.notify_user
    def save_graph_config(self):
        self.model.buffered_graph_config = self.get_position_dict()

    def load_graph_config(self):
        """Return a node position dict from buffer item."""
        self._apply_graph_config(self.model.buffered_graph_config)

    def save_hierarchy_config(self):
        hierarchy_config = self.model.config(
            self.selected_char_instance)
        self.model.buffered_hierarchy_config = hierarchy_config

    def load_hierarchy_config(self):
        self._apply_hierarchy_config(self.model.buffered_hierarchy_config)
        self.draw_char()

    def print_nodes(self):
        nodes = self.view.get_nodes()
        LOGGER.debug('nodes:')
        for node in nodes:
            LOGGER.debug('{}- {}'.format(SPACE, node))

    def print_ancestors(self):
        """Print selected limb's ancestors."""
        pprint.pprint(self.model.get_limb_ancestors())

    def delete_selected_limbs(self):
        for limb_instance in self.selected_limb_instances:
            warning_dialog = dialogs.ConfirmDialog(
                "You are about to delete '{}' limb and all of it's children."
                "\n\nDo you still want to continue?".format(
                    self.model.get_limb_name(limb_instance)))
            if warning_dialog.exec_():
                LOGGER.debug('Deleting limb {}...'.format(limb_instance))
                self.model.delete_limb(limb_instance)
            self.draw_char()

    @decorators.notify_user
    def create_guides(self):
        self.model.create_guides(
            self.selected_char_instance, self.get_position_dict(),
            self.get_size_dict())

    @decorators.notify_user
    def create_base_joints(self):
        self.model.create_base_joints(
            self.selected_char_instance, self.get_position_dict(),
            self.get_size_dict())

    @decorators.notify_user
    def create_skin_joints(self):
        self.model.create_skin_joints(
            self.selected_char_instance, self.get_position_dict(),
            self.get_size_dict())

    @decorators.notify_user
    def create_controllers(self):
        self.model.create_controllers(
            self.selected_char_instance, self.get_position_dict(),
            self.get_size_dict())

    @decorators.notify_user
    def build_rig(self):
        """Build Rig."""
        self.model.build_rig(self.selected_char_instance)
