import logging
import traceback
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.qt import dialogs
from .model_bank import lib
from . import view


class Controller(object):
    """Controller Class."""

    def __init__(self, model):
        """Create a new Automonk Controller instance."""
        logging.info(model)
        super(Controller, self).__init__()
        self.model = model
        self.view = view.View(self)

        self.selected_limb_instance_index = None

    # Decorator ###############################################################
    def notify_user(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.info('Applying safe decorator to func: {}...'.format(func))
            try:
                func(*args, **kwargs)
            except Exception as e:
                logging.info('An Exception occured!')
                print '-' * 80
                traceback.print_exc()
                print '-' * 80
                error_dialog = dialogs.ErrorDialog(e.message)
                error_dialog.exec_()
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    # View methods ############################################################
    def fire_view(self):
        self.view.controller = self
        self.view.show()

    def init_presets():
        presets = list(lib.HIERARCHY_PRESETS)
        presets.insert(0, 'none')
        self.view.init_presets(presets)
    ###########################################################################

    # Model methods ###########################################################
    def get_asset(self):
        return tools.get_scene_info('asset')

    def get_chars(self):
        return self.model.chars

    def create_char(self, char_name):
        if char_name in self.model.chars:
            logging.error(
                "A char named '{}' already exists".format(char_name))
            return False
        char_instance = char.Char(char_name)
        char_instance.create_root()
        self.selected_limb_instance_index = 0
        self.model.chars.append(char_name)
        self.model.chars_instances[char_name] = char_instance
        self.view._update_chars()

    def update_chars(self):
        self.view.update_new_limb_type_combo_box()

    def add_limb(self, new_limb_type):
        logging.debug('new_limb_type: {}'.format(new_limb_type))
        if not limbs.is_valid_type(new_limb_type):
            raise RuntimeError('Invalid Limb Type {}'.format(new_limb_type))

        new_limb_object = limbs._MEMBER_TYPES.get(new_limb_type)
        logging.debug(
            'new_limb_object: {}'.format(new_limb_object))

        selected_char_instance = self.get_char_instance(
            self.view.get_selected_char_name())
        logging.debug(
            'selected_char_instance: {}'.format(selected_char_instance))

        selected_limb_instances = self.get_selected_limb_instances()
        if selected_limb_instances:
            selected_limb_instance = selected_limb_instances[-1]
            logging.debug(
                'selected_limb_instance: {}'.format(selected_limb_instance))

            new_limb_object(selected_limb_instance)
        self.view.draw_char()

    def get_char_instance(self, char_name):
        return self.model.chars_instances.get(char_name)

    def set_current_limbs(self, selected_limbs):
        selected_limbs_name = []
        selected_limbs_color = []
        for selected_limb in selected_limbs:
            selected_limbs_name.append(selected_limb.get_limb_name())
            selected_limbs_color.append(selected_limb.get_color())
        self.view.set_current_limb(selected_limbs_name, selected_limbs_color)

    def parent_limb(self, child_limbs, parent_limb):
        for child_limb in child_limbs:
            logging.debug(
                "Reparenting child_limb '{}' to parent_limb '{}'...".format(
                    child_limb, parent_limb))
            child_limb.set_parent(parent_limb)
        self.view.draw_char()

    def get_selected_limb_instances(self):
        return self.view.get_selected_limb_instances()

    @notify_user
    def set_limb_type(self, _type):
        """Set Limb segments Value."""
        self.model.set_limb_type()

    @notify_user
    def add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        selected_limb_instances = self.controller.get_selected_limb_instances()
        if not selected_limb_instances:
            # logging.error("Please select a limb to add the new limb to.")
            raise exceptions.LimbSelectionError('No Limb selected.')
        self.model.add_limb()

    @notify_user
    def _parent_limbs(self):
        """Parent every selected limb as children of the last selected limb."""
        selected_limbs = self.controller.get_selected_limb_instances()
        if len(selected_limbs) < 2:
            raise exceptions.LimbSelectionError(
                'Please Select at least two limbs to reparent.')
        self.controller.parent_limb(
            child_limbs=selected_limbs[:-1], parent_limb=selected_limbs[-1])

    @notify_user
    def print_char_dict(self):
        """Print Character's config Dict"""
        self.model.print_char_dict()
