import os
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import dockable_ui
from supa.tools.lib.py_tools.rigging import rig_ik_chain
from supa.tools.lib.py_tools.maya import selection, get_type_objects


reload(rig_ik_chain)
reload(selection)
reload(get_type_objects)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

current_file_path = os.path.abspath(__file__)
LOGGER.debug('current_file_path: {}'.format(current_file_path))

current_file_path_parts = current_file_path.split(os.path.sep)
LOGGER.debug('current_file_path_parts: {}'.format(current_file_path_parts))

current_file_dir = os.path.sep.join(current_file_path_parts[:-1])
LOGGER.debug('current_file_dir: {}'.format(current_file_dir))

ICONS_PATH = os.path.join(current_file_dir, '_icons', 'maya')
ITEM_TYPES = (
    ('objectSet', 'out_objectSet.png'),
    ('nurbsCurve', 'out_nurbsCurve.png'),
    ('mesh', 'pickGeometryObj.png'),
    ('lattice', 'out_lattice.png'),
    ('locator', 'out_locator.png'),
    ('joint', 'out_joint.png'),
)


class SelectionUiModel():
    def __init__(self):
        logger = logging.getLogger('SelectionUiModel')
        logger.setLevel(logging.INFO)
        logger.debug('__init__')

        self.selected_object_type = []
        self.found_items = []
        self.full_scene = False


class SelectionUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'selection_ui'

    def __init__(self, model_instance, parent=None):
        super(SelectionUi, self).__init__(parent=parent)

        logger = logging.getLogger('SelectionUi')
        logger.setLevel(logging.INFO)
        logger.debug('__init__')

        self.model = model_instance

        self.positive_palette = QtGui.QPalette(QtGui.QColor(0, 255, 0))
        self.null_palette = QtGui.QPalette(QtGui.QColor(88, 88, 88))

        layout = QtWidgets.QVBoxLayout()

        # Group Box -----------------------------------------------------------
        filtering_group_box = QtWidgets.QGroupBox('Filter by type')
        filtering_group_box_layout = QtWidgets.QVBoxLayout()
        filtering_group_box.setLayout(filtering_group_box_layout)
        # ----------------------------------------------------------------------

        # CheckBox ------------------------------------------------------------
        check_box_layout = QtWidgets.QHBoxLayout()

        scene_filtering_check_box = QtWidgets.QCheckBox()
        scene_filtering_check_box.stateChanged.connect(
            self._scene_filtering_check_box_changed)

        check_box_label = QtWidgets.QLabel('Allow Full Scene filtering')

        check_box_layout.addWidget(scene_filtering_check_box)
        check_box_layout.addWidget(check_box_label)
        # ----------------------------------------------------------------------

        # Combo Box -----------------------------------------------------------
        type_combo_box = QtWidgets.QComboBox()
        for item_type, icon_name in ITEM_TYPES:
            icon_path = os.path.join(ICONS_PATH, icon_name)
            pixmap = QtGui.QPixmap(icon_path)
            icon = QtGui.QIcon(pixmap)
            type_combo_box.addItem(icon, item_type)

        type_combo_box.activated[unicode].connect(
            self._type_combo_box_activated)
        # type_combo_box.activated.connect(self._combo_box_highlighted)
        # ----------------------------------------------------------------------

        # Button --------------------------------------------------------------
        self.select_found_items_button = QtWidgets.QPushButton(
            'Select Found Items')
        self.select_found_items_button.clicked.connect(
            self._select_found_items_button_clicked)
        self.select_found_items_button.setDisabled(True)
        # ----------------------------------------------------------------------

        filtering_group_box_layout.addLayout(check_box_layout)
        filtering_group_box_layout.addWidget(type_combo_box)
        filtering_group_box_layout.addWidget(self.select_found_items_button)

        layout.addWidget(filtering_group_box)

        self.setLayout(layout)

        self._initialize()

    # Private methods #########################################################
    def _initialize(self):
        amount = len(self.model.found_items)
        LOGGER.debug('amount: {}'.format(amount))
        self._update_select_found_items_button(amount)

    def _update_select_found_items_button(self, amount):
        if amount:
            plural = ''
            if amount > 1:
                plural = 's'
            self.select_found_items_button.setText(
                "Select '{}' found item{}".format(amount, plural))
            self.select_found_items_button.setDisabled(False)
            self.select_found_items_button.setPalette(self.positive_palette)
        else:
            self.select_found_items_button.setText('Nothing were found')
            self.select_found_items_button.setDisabled(True)
            self.select_found_items_button.setPalette(self.null_palette)

    # Callbacks ###############################################################
    def _type_combo_box_activated(self, item_type):
        self.model.selected_object_type = item_type
        LOGGER.debug(self.model.selected_object_type)

        self.model.found_items = \
            get_type_objects.get_type_objects_from_selected(
                self.model.selected_object_type, self.model.full_scene)
        LOGGER.info(
            'self.model.found_items: {}'.format(self.model.found_items))
        amount = len(self.model.found_items)
        plural = ''
        if amount > 1:
            plural = 's'
        LOGGER.info("Found '{}' item{}.".format(amount, plural))
        self._update_select_found_items_button(amount)

    def _select_found_items_button_clicked(self):
        if not self.model.found_items:
            LOGGER.warning(
                'No item has been found yet so there is nothing to select!')
        else:
            LOGGER.info(
                'Selecting {} items...'.format(len(self.model.found_items)))
            for item in self.model.found_items:
                LOGGER.debug('item: {}'.format(item))
            selection.select_items(items=self.model.found_items)

    def _scene_filtering_check_box_changed(self, state):
        LOGGER.debug('state: {}'.format(state))
        if state:
            LOGGER.info(
                "Allowing full scene filtering when nothing's selected")
            self.model.full_scene = True
        else:
            LOGGER.info(
                "Prohibiting full scene filtering when nothing's selected")
            self.model.full_scene = False
