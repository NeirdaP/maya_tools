"""Smart Arcs Controllers."""
from smks_core.utils.python import logging_tools
import pprint
from smks_core.utils.maya import selection
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog
from . import sa_builder
# from . import sa_view
from . import sa_dialogs


SPACE = ' ' * 4


class SmartArcsController(object):
    """Smart Arc Object."""

    system_attr = 'system'
    default_base_name = 'smart_arc_system#'

    def __init__(self, model, view):
        """Constructor."""
        super(SmartArcsController, self).__init__()
        self.config = {
            'base_name': '',
            'global_radius': 1.0,
            'sides': 'lr',
            'joint_radius': 1.0,
            'center_loc': None,
            'ctrl_lines': [],
            'arcs': [],
            'arc_nodes': [],
            'joints': [],
        }

        self.model = model
        self.view = view

        self.view.set_controller(self)

    def set_model(self, model):
        """Set a new model instance."""
        self.model = model

    def query_base_name(self):
        """Ask User to Provide System Base Name."""
        my_instance = NameInputDialog(
            name=self.default_base_name, parent=self.view)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name

    def query_sides(self):
        """Query Sides."""
        my_instance = sa_dialogs.SidesDialog(parent=self.view)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name

    def create_smart_arcs_system(self):
        """Create a new smart arcs system."""
        builder = sa_builder.SmartArcsBuilder()
        builder.set_base_name(self.query_base_name())
        builder.set_sides(self.query_sides())
        builder.create()

        LOGGER.debug(
            'Succesfully created new smart arcs system: {}'.format())
        LOGGER.debug('with config:')

    def load_smart_arc_system(self):
        """Load an already existing Smart Arc system."""
        selected_locators = selection.get_selected_locators()
        if selected_locators:
            self.model.center_loc = selected_locators[0]
        self.view.update()

    def select_smart_arcs_system(self):
        """Load an already existing Smart Arc system."""
        selected_locators = selection.get_selected_locators()
        if selected_locators:
            smart_arc_locator = selected_locators[0]
            sa_builder.SmartArcsBuilder(model=self.model)
        self.view.update()

    def delete_selected_smart_arcs_system(self):
        """."""
        LOGGER.debug('Deleting self.system...')
        if self.system:
            config = self.get_config()
            pprint.pprint(config)
            deletables = (
                'ctrl_lines', 'arcs', 'arc_nodes', 'joints', 'center_loc')
            builder = sa_builder.SmartArcsBuilder(model=self.model)
            for key, value in config.iteritems():
                if key in deletables:
                    builder.delete_nodes(value)
        self.view.update()

    def set_base_name(self, base_name):
        """Set new base_name."""
        self.base_name = base_name

    def set_sides(self, sides):
        """Set new_sides."""
        self.sides = sides

    def get_joints(self):
        """Get Joints."""
        for joint in self.joints:
            LOGGER.debug(joint)
        return self.joints

    def get_config(self):
        """Get Configuration dict."""
        return self.config

    def set_config(self, config):
        """Set Configuration dict."""
        for key, value in config.iteritems():
            LOGGER.debug(
                'setting self.config[{}] to value {}...'.format(
                    key, value))
            self.config[key] = value
