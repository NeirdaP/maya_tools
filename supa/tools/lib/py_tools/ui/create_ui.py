import logging
from qtpy import QtWidgets, QtCore
from supa.tools.lib.py_tools.ui.templates import extendable_model, dockable_ui
from supa.tools.lib.py_tools.ui.tools import ui_tools
from supa.tools.lib.py_tools.ui.blocs import type_combo_box, axis_combo_box
from supa.tools.lib.py_tools.rigging import create

reload(extendable_model)
reload(dockable_ui)
reload(ui_tools)
reload(type_combo_box)
reload(axis_combo_box)
reload(create)


class CreateModel(extendable_model.ExtendableModel):
    def __init__(self):
        self.transform_type_index = 0
        self.shape_type_index = 0
        self.shape_preset_index = 0
        self.shape_direction_index = 0

        self.transform_type = None
        self.shape_type = None
        self.shape_preset = None
        self.shape_direction = None


class CreateView(dockable_ui.DockableUi):
    ui_name = 'CreateView'

    def __init__(self, controller, model, parent=None):
        super(CreateView, self).__init__(parent=parent)

        self.model = model
        self.controller = controller

        layout = QtWidgets.QVBoxLayout()

        h_layout = QtWidgets.QHBoxLayout()
        self.hideable_widgets = []
        hideable_class = (
            type_combo_box.ShapePresetComboBox,
            axis_combo_box.ShapeDirectionComboBox,)
        settings = (
            (
                type_combo_box.TransformTypeComboBox,
                self.transform_type_activated
            ),
            (
                type_combo_box.ShapeTypeComboBox,
                self.shape_type_activated
            ),
            (
                type_combo_box.ShapePresetComboBox,
                self.shape_preset_activated
            ),
            (
                axis_combo_box.ShapeDirectionComboBox,
                self.transform_type_activated
            ),
        )
        combo_boxes = []
        for combo_box_class, callback in settings:
            v_layout = QtWidgets.QVBoxLayout()

            label = QtWidgets.QLabel(combo_box_class.__doc__.strip())
            label.setAlignment(QtCore.Qt.AlignCenter)

            combo_box = combo_box_class()
            combo_box.setToolTip(callback.__doc__)

            if combo_box_class in hideable_class:
                self.hideable_widgets.append(label)
                self.hideable_widgets.append(combo_box)

            v_layout.addWidget(label)
            v_layout.addWidget(combo_box)
            v_layout.addStretch()

            h_layout.addLayout(v_layout)

            combo_boxes.append(combo_box)
        self.transform_type_combo_box = combo_boxes[0]
        self.shape_type_combo_box = combo_boxes[1]
        self.shape_preset_combo_box = combo_boxes[2]
        self.shape_direction_combo_box = combo_boxes[3]

        self.shape_type_combo_box.activated[unicode].connect(
            self.shape_type_activated)

        h_layout.addStretch()

        layout.addLayout(h_layout)

        for callback in (self.controller.create_items, ):
            button = QtWidgets.QPushButton(
                ui_tools.get_name_from_callback(callback))
            button.clicked.connect(callback)
            layout.addWidget(button)

        layout.addStretch()
        self.setLayout(layout)

    def transform_type_activated(self, text):
        self.model.transform_type = self.transform_type_combo_box.get()

    def shape_type_activated(self, text):
        self.model.shape_type = self.shape_type_combo_box.get()
        if text == 'nurbsCurve':
            state = True
        else:
            state = False
        for widget in self.hideable_widgets:
            widget.setEnabled(state)

    def shape_preset_activated(self, text):
        self.model.shape_preset = self.shape_preset_combo_box.get()

    def shape_direction_activated(self, text):
        self.model.shape_direction = self.shape_direction_combo_box.get()


class CreateController(object):
    def __init__(self, model):
        super(CreateController, self).__init__()
        self.model = model
        self.view = CreateView(self, self.model)

    def create_items(self):
        logger = logging.getLogger('create_items')
        logger.setLevel(logging.DEBUG)

        logger.debug('-' * 80)
        logger.debug(
            'self.model.transform_type: {}'.format(self.model.transform_type))
        logger.debug(
            'self.model.shape_type: {}'.format(self.model.shape_type))
        logger.debug(
            'self.model.shape_preset: {}'.format(self.model.shape_preset))
        logger.debug(
            'self.model.shape_direction: {}'.format(
                self.model.shape_direction))
        logger.debug('-' * 80)

    def show(self):
        self.view.show()
