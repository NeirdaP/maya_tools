import logging
import traceback
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.qt import dialogs
from .model_bank import lib, exceptions
from . import view


class Controller(object):
    """Controller Class."""

    def __init__(self, model):
        """Create a new Automonk Controller instance."""
        logging.info(model)
        super(Controller, self).__init__()
        self.model = model
        self.view = view.View(self)

        self._selected_char_name = None
        self._selected_char_instance = None
        self._selected_limb_instances = []

    @property
    def selected_char_name(self):
        self._selected_char_name = self.get_selected_char_name()
        return self._selected_char_name

    @property
    def selected_char_instance(self):
        logging.info('self._selected_char_name: {}'.format(
            self._selected_char_name))
        self._selected_char_instance = self.model.chars_instances.get(
            self.selected_char_name)
        logging.info('self._selected_char_instance: {}'.format(
            self._selected_char_instance))
        return self._selected_char_instance

    @property
    def selected_limb_instances(self):
        return self._selected_limb_instances

    # Decorator ###############################################################
    def notify_user(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.debug(
                "Applying 'notify_user' decorator to func: {}...".format(
                    func.__name__))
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
        self.view.show()

    def init_presets(self):
        presets = list(lib.HIERARCHY_PRESETS)
        presets.insert(0, 'none')
        self.view.init_presets(presets)
    ###########################################################################

    # Model methods ###########################################################
    def get_asset(self):
        return tools.get_scene_info('asset')

    def update_chars(self):
        self.view.update_new_limb_type_combo_box()

    def get_char_instance(self, char_name):
        return self.model.chars_instances.get(char_name)

    def set_current_limbs(self, selected_limbs):
        selected_limbs_name = []
        selected_limbs_color = []
        for selected_limb in selected_limbs:
            selected_limbs_name.append(selected_limb.get_limb_name())
            selected_limbs_color.append(selected_limb.get_color())
        self.view.set_current_limb(selected_limbs_name, selected_limbs_color)

    def get_selected_char_name(self):
        return self.view.get_selected_char_name()

    def get_selected_limb_instances(self):
        return self.view.get_selected_limb_instances()

    def update_chars_combo_box(self):
        logging.info('self.model.chars: {}'.format(self.model.chars))
        self.view.update_chars_combo_box(self.model.chars)

    # View callbacks ----------------------------------------------------------
    @notify_user
    def create_char(self):
        """Create a new char instance."""
        asset = self.get_asset()
        name_dialog = dialogs.NameInputDialog(name=asset, parent=self.view)
        if name_dialog.exec_():
            char_name = name_dialog.textValue()
            logging.info('Creating new char nammed: {}...'.format(char_name))
            self.model.create_char(char_name)
            self.update_chars_combo_box()
            self.draw_char()

    @notify_user
    def draw_char(self):
        logging.info('self.selected_char_instance: {}'.format(
            self.selected_char_instance))
        self.view.draw_char(self.selected_char_instance)

    @notify_user
    def set_limb_type(self, _type):
        """Set Limb segments Value."""
        self.model.set_limb_type()

    @notify_user
    def check_limb_type(self, limb_type):
        """."""
        self.model.check_limb_type(limb_type)

    @notify_user
    def add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        selected_limb_instances = self.get_selected_limb_instances()
        if not selected_limb_instances:
            # logging.error("Please select a limb to add the new limb to.")
            raise exceptions.LimbSelectionError('No Limb selected.')

        if self.selected_limb_instances:
            selected_limb_instance = selected_limb_instances[-1]
            logging.debug(
                'selected_limb_instance: {}'.format(selected_limb_instance))

        new_limb_type = self.view.get_new_limb_type()
        logging.debug('new_limb_type: {}'.format(new_limb_type))
        self.model.add_limb(selected_limb_instance, new_limb_type)

        self.draw_char()

    @notify_user
    def parent_limbs(self):
        """Parent every selected limb as children of the last selected limb."""
        selected_limbs = self.controller.get_selected_limb_instances()
        if len(selected_limbs) < 2:
            raise exceptions.LimbSelectionError(
                'Please Select at least two limbs to reparent.')
        self.model.parent_limb(
            child_limbs=selected_limbs[:-1], parent_limb=selected_limbs[-1])
        self.draw_char()

    @notify_user
    def print_char_dict(self):
        """Print Character's config Dict"""
        logging.info('self.selected_char_instance: {}'.format(
            self.selected_char_instance))
        self.model.print_char_dict(self.selected_char_instance)

    @notify_user
    def get_limb_types(self):
        self.model.get_limb_types()

    def update_char_edit_widget_display(self):
        self.view.update_char_edit_widget_display(self.model.chars)
