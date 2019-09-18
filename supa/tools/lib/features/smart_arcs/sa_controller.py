"""Smart Arcs Controllers."""
import logging
import pprint
from qtpy import QtWidgets
from supa.tools.lib.py_tools.maya import selection
from . import sa_builder, sa_view, sa_system
reload(selection)
reload(sa_builder)
reload(sa_view)
reload(sa_system)


class SmartArcsController(QtWidgets.QWidget):
    """Smart Arc Object."""

    def __init__(self, model):
        """Constructor."""
        super(SmartArcsController, self).__init__()
        self.model = model

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.view = sa_view.SmartArcsView(
            controller=self,
            model=self.model,
        )

        layout.addWidget(self.view)
        self.setLayout(layout)

    def create_smart_arcs_system(self):
        """Create a new smart arcs system."""
        self.system = sa_system.SmartArcsSystem()
        self.system.set_base_name(self.view.query_base_name())
        builder = sa_builder.SmartArcsBuilder(model=self.system)
        self.model.center_loc = builder.create(self.system)
        logging.info(
            'Succesfully created new smart arcs system: {}'.format(self.system))
        logging.info('with config:')
        pprint.pprint(self.system.get_config())

        self.view.update()

    def load_smart_arc_system(self):
        """Load an already existing Smart Arc system."""
        selected_locators = selection.get_selected_locator()
        if selected_locators:
            self.model.center_loc = selected_locators[0]
        self.view.update()

    def delete_selected_smart_arcs_system(self):
        """."""
        logging.info('Deleting self.system...')
        if self.system:
            config = self.system.get_config()
            pprint.pprint(config)
            deletables = (
                'ctrl_lines', 'arcs', 'arc_nodes', 'joints', 'center_loc')
            builder = sa_builder.SmartArcsBuilder(model=self.system)
            for key, value in config.iteritems():
                if key in deletables:
                    builder.delete_nodes(value)
        self.view.update()
