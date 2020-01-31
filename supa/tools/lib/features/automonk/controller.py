import logging
import pprint
import traceback
import json
import ast
import re
import copy
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.qt import dialogs
from .model_bank import builder, exceptions, presets as model_presets
from . import view

print '(module) {}'.format(__name__)

SPACE = ' ' * 4


class Controller(object):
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
        return tools.get_scene_info('asset')

    @staticmethod
    def get_dict_from_str(config_str):
        logging.info('config_str ({}): {}'.format(
            type(config_str), config_str))
        print 'ast.literal_eval(json.loads({}))'.format(config_str)
        safe_config_str = re.sub(r"<[^>]*>", r'None', config_str)
        config_dict = ast.literal_eval(json.loads(safe_config_str))
        logging.info('config_dict ({}): {}'.format(
            type(config_dict), config_dict))
        print('{}'.format('-' * 80))
        return config_dict

    def __init__(self, model):
        """Create a new Automonk Controller instance."""
        logging.debug(model)
        super(Controller, self).__init__()

        # Widgets
        self.model = model
        self.view = view.View(self)
        self.builder = builder.Builder()

        # Properties
        self._selected_char_name = None
        self._selected_char_instance = None
        self._selected_limb_instances = []

#  __   ___  __   __   __       ___  __   __   __
# |  \ |__  /  ` /  \ |__)  /\   |  /  \ |__) /__`
# |__/ |___ \__, \__/ |  \ /~~\  |  \__/ |  \ .__/
#
    def notify_user(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.debug(
                "Applying 'notify_user' decorator to func: {}...".format(
                    func.__name__))
            try:
                func(*args, **kwargs)
            except Exception as e:
                logging.debug('An Exception occured!')
                print '-' * 80
                traceback.print_exc()
                print '-' * 80
                error_dialog = dialogs.ErrorDialog(e.message)
                error_dialog.exec_()
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    def smart_print(func):
        """Decorator that prints given informations in a nice way."""
        def inner(*args, **kwargs):
            hard_balise = '*' * 80
            soft_balise = '-' * 80
            logging.debug(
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
        self._selected_char_name = self.view.get_selected_char_name()
        logging.debug('self._selected_char_name: {}'.format(
            self._selected_char_name))
        return self._selected_char_name

    @property
    def selected_char_instance(self):
        self._selected_char_instance = self.model.chars_instances.get(
            self.selected_char_name)
        logging.debug('self._selected_char_instance: {}'.format(
            self._selected_char_instance))
        return self._selected_char_instance

    @property
    def selected_limb_instances(self):
        self._selected_limb_instances = self.view.get_selected_limb_instances()
        return self._selected_limb_instances

    @property
    def selected_limb_instance(self):
        return self.selected_limb_instances[-1]

    @property
    def new_limb_type(self):
        return self.view.selected_limb_type

#  __               __   ___  __            ___ ___       __   __   __
# |__) |  | | |    |  \ |__  |__)     |\/| |__   |  |__| /  \ |  \ /__`
# |__) \__/ | |___ |__/ |___ |  \     |  | |___  |  |  | \__/ |__/ .__/
#
    def _get_buffered_graph_config(self):
        """Return a node position dict from buffer item."""
        return self.get_dict_from_str(self.builder.get_graph_config())

    def _get_buffered_hierarchy_config(self):
        """Return a hierarchy dict from buffer item."""
        buffered_hierarchy_config_str = self.builder.get_hierarchy_config()
        return self.get_dict_from_str(buffered_hierarchy_config_str)

#         ___                ___ ___       __   __   __
# \  / | |__  |  |     |\/| |__   |  |__| /  \ |  \ /__`
#  \/  | |___ |/\|     |  | |___  |  |  | \__/ |__/ .__/
#
    # View Private Methods ####################################################
    def _apply_graph_config(self, config_dict):
        self.view.apply_graph_config(config_dict)

    @notify_user
    def fire_view(self):
        self.view.show()
        self._init_view()

    def _init_view(self):
        logging.debug('initializing presets...')
        presets = list(model_presets.PRESETS_LIST)
        presets.insert(0, 'none')
        self.view.init_presets(presets)
        self.view.init_limb_types(self.model.limb_types)
        self.view.init_selected_limb_buttons()

    @notify_user
    def init_limb_types(self):
        logging.debug('initializing presets...')

    @notify_user
    def apply_preset(self, preset):
        warning_dialog = dialogs.ConfirmDialog(
            "You are about to apply the '{}' preset.\nEvery modification you "
            "made on the limbs will be lost.\n\nDo you still want to continue?"
            .format(preset))
        if warning_dialog.exec_():
            logging.debug("Applying preset '{}'...".format(preset))

            logging.debug("{}Applying Hierarchy Config...".format(SPACE))
            preset_hierarchy_config = self.model.get_preset_config(preset)
            logging.debug('{}preset_hierarchy_config: {}'.format(
                SPACE * 2, preset_hierarchy_config))
            if not preset_hierarchy_config:
                raise exceptions.ConfigError(
                    "Preset '{}' returned an empty hierarchy config dict."
                    .format(preset))
            self._apply_hierarchy_config(preset_hierarchy_config)

            logging.debug("{}Applying Graph Config...".format(SPACE))
            preset_graph_config = self.view.get_preset_config(preset)
            logging.info('{}preset_graph_config: {}'.format(
                SPACE * 2, preset_graph_config))
            if not preset_graph_config:
                raise exceptions.ConfigError(
                    "Preset '{}' returned an empty graph config dict."
                    .format(preset))
            self._apply_graph_config(preset_graph_config)

    @notify_user
    def apply_default_hierarchy_config(self):
        default_config = copy.deepcopy(model_presets.DEFAULT_HIERARCHY_CONFIG)
        logging.info('default_config: {}'.format(default_config))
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
        logging.debug("{}Updating Character Graph...".format(SPACE))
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
        logging.debug('Returning {} limb_name: {}'.format(
            limb_instance, limb_name))
        return limb_name

    def get_limb_segments(self, limb_instance):
        return self.model.get_limb_segments(limb_instance)

    def get_limb_children(self, limb_instance):
        return self.model.get_limb_children(limb_instance)

    # @notify_user
    def update_chars(self):
        self.view.update_new_limb_type_combo_box()

    # @notify_user
    def get_char_instance(self, char_name):
        return self.model.chars_instances.get(char_name)

    @notify_user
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

    @notify_user
    def set_limb_type(self, _type):
        """Set Limb segments Value."""
        self.model.set_limb_type()

    @notify_user
    def check_limb_type(self, limb_type):
        """Ask model is provided limb_type is valid."""
        self.model.check_limb_type(limb_type)

    @notify_user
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
    @notify_user
    def update_chars_combo_box(self):
        logging.debug('self.model.chars: {}'.format(self.model.chars))
        self.view.update_chars_combo_box(self.model.chars)

    @notify_user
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
            logging.debug('Creating new char nammed: {}...'.format(char_name))
            self.model.create_char(char_name)
            self.update_chars_combo_box()
            self.draw_char()

    @notify_user
    def draw_char(self):
        """Order the view to draw the current character limb structure."""
        logging.debug('self.selected_char_instance: {}'.format(
            self.selected_char_instance))
        hierarchy_dict = self.model.config(
            self.selected_char_instance)
        self.view.draw_char(hierarchy_dict)

    @notify_user
    def add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        if not self.selected_limb_instances:
            # logging.error("Please select a limb to add the new limb to.")
            raise exceptions.LimbSelectionError('No Limb selected.')

        logging.debug('self.selected_limb_instance: {}'.format(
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

    @notify_user
    def update_char_edit_widget_display(self):
        self.view.update_char_edit_widget_display(self.model.chars)

    @notify_user
    def save_graph_config(self):
        raw_dict = self.view.get_nodes_position()
        position_dict = {}
        for limb_instance, position in raw_dict.iteritems():
            print('{}limb_instance: {}'.format(SPACE, limb_instance))
            limb_name = limb_instance.name
            print('{}limb_name: {}'.format(SPACE * 2, limb_name))
            print('{}position: {}'.format(SPACE * 2, position))
            position_dict[limb_name] = position

        print('{}\nposition_dict:'.format('-' * 80))
        pprint.pprint(position_dict)
        print('-' * 80)

        # convert to string
        position_str = json.dumps(str(position_dict))
        logging.info('position_str: {}'.format(position_str))

        self.builder.update_graph_config(position_str)

    def load_graph_config(self):
        """Return a node position dict from buffer item."""
        self._apply_graph_config(self._get_buffered_graph_config())

    def save_hierarchy_config(self):
        hierarchy_config = self.model.config(
            self.selected_char_instance)
        hierarchy_config_str = json.dumps(str(hierarchy_config))
        logging.info('hierarchy_config_str: {}'.format(hierarchy_config_str))
        self.builder.update_hierarchy_config(hierarchy_config_str)

    def load_hierarchy_config(self):
        buffered_hierarchy_config = self._get_buffered_hierarchy_config()
        logging.info(buffered_hierarchy_config)
        self._apply_hierarchy_config(buffered_hierarchy_config)
        self.draw_char()

    def print_nodes(self):
        nodes = self.view.get_nodes()
        logging.info('nodes:')
        for node in nodes:
            logging.info('{}- {}'.format(SPACE, node))

    def print_ancestors(self):
        pprint.pprint(self.selected_limb_instance.ancestors)

    def delete_selected_limbs(self):
        for limb_instance in self.selected_limb_instances:
            warning_dialog = dialogs.ConfirmDialog(
                "You are about to delete '{}' limb and all of it's children."
                "\n\nDo you still want to continue?".format(
                    self.model.get_limb_name(limb_instance)))
            if warning_dialog.exec_():
                logging.info('Deleting limb {}...'.format(limb_instance))
                self.model.delete_limb(limb_instance)
            self.draw_char()
