import logging
from qtpy import QtWidgets, QtCore
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance
from supa.tools.lib.py_tools.ui.templates import extendable_model, dockable_ui
from supa.tools.lib.py_tools.ui.tools import ui_tools
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.ui import rigging_ui_generate_widget, shape_tools_widget
from supa.tools.lib.py_tools.ui import shape_aspect_widget, rigging_features_widget
from supa.tools.lib.py_tools.ui import skinning_widget
from supa.tools.lib.py_tools.rigging import rig_tools

reload(extendable_model)
reload(dockable_ui)
reload(rigging_ui_generate_widget)
reload(rigging_features_widget)
reload(shape_tools_widget)
reload(shape_aspect_widget)
reload(skinning_widget)
reload(rig_tools)
reload(ui_tools)
reload(dialogs)


SPACE = ' ' * 4


class RiggingToolsUiModel(extendable_model.ExtendableModel):
    def __init__(self):
        super(RiggingToolsUiModel, self).__init__()

        self.centers_selection_seq = []
        self.ups_selection_seq = []
        self.created_objects = []
        self.parent_items = 2
        self.orient = 2
        self.item_type = 'joint'
        self.base_name = ''
        self.suffix = ''
        self.show_local_axis = True
        # self.add_controllers = False
        self.auto_mirror = False
        self.local_axis = True
        self.rig_mode = rig_tools.RIG_MODES[0]

        # generate_from_ffd_ui attributes
        self.add_nulls = True
        self.auto_skin = True
        self.auto_rig = True

        # Shapes_ui specifics
        self.edges = []
        self.curve_scripts = {}
        self.shapes_lib = {}
        self.item_ref_position = ''
        self.name = ''
        self.replace_shape = 2
        self.selected_shape = ''
        self.selected_shape_index = 0
        self.sorted_shapes = []
        self.shapes_dicts = {}
        self.cancel_null = 2
        self.shape_scale = (1, 1, 1)
        self.shape_direction = (1, 0, 0)

        # ui
        self.curve_script_ui = None
        self.item_type_ui = None
        self.add_controllers_ui = None
        self.shape_manager_ui = None

        # update_shape_from_vertices specifis
        self.controller = None

        # Rig_ik_chain
        self.joints_amount = 100
        self.up_object = ''
        self.curve = ''

        self.auto_color = True

        self.reselect_center_idx = 0
        self.reselect_up_idx = 0


class RiggingToolsUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'rigging_ui'

    def __init__(self, model, parent=None):
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        self.model = model

        super(RiggingToolsUi, self).__init__(parent=parent)

        # Setup window's properties
        logger.debug('Setting Window Flags...')
        self.setWindowFlags(QtCore.Qt.Window)
        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)

        layout = QtWidgets.QVBoxLayout()

        # Create Tabs ---------------------------------------------------------
        tabs = QtWidgets.QTabWidget()

        # Extend Model
        extra_models = (
            skinning_widget.SkinningWidgetModel(),
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model)

        # Add Tabs
        contents = (
            rigging_ui_generate_widget.RiggingUiGenerateWidget(
                model=self.model, controller=self),
            shape_aspect_widget.ShapeAspectWidget(
                model=self.model),
            shape_tools_widget.ShapeToolsWidget(
                model=self.model),
            rigging_features_widget.RiggingFeaturesWidget(
                model=self.model),
            skinning_widget.SkinningWidget(model=self.model)
        )
        for content in contents:
            tabs.addTab(content, content.__class__.__name__)
        # ----------------------------------------------------------------------

        layout.addWidget(tabs)
        layout.addStretch(1)
        self.setLayout(layout)

    # Public methods ##########################################################
    def register(self, publisher, subscriber, event, callback):
        logger = logging.getLogger('register')
        logger.setLevel(logging.INFO)
        logger.debug(
            "registering subscriber '{}', to publisher '{}'".format(
                subscriber, publisher))
        logger.debug('event: {}'.format(event))
        logger.debug('callback: {}'.format(callback))
        publisher.register(event, subscriber, callback)
