import logging
from qtpy import QtWidgets, QtCore
from supa.tools.lib.py_tools.ui.templates import extendable_model, dockable_ui
from supa.tools.lib.py_tools.ui.tools import ui_tools
from supa.tools.lib.py_tools.ui.blocs import type_combo_box, axis_combo_box
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import create

reload(extendable_model)
reload(dockable_ui)
reload(ui_tools)
reload(type_combo_box)
reload(axis_combo_box)
reload(selection)
reload(create)

LOGGER = logging.getLogger('smart_create_items')
LOGGER.setLevel(logging.DEBUG)


class Dialog(QtWidgets.QDialog):
    def __init__(self, amount, parent=None):
        super(Dialog, self).__init__(parent=parent)

        # self.setModal(True)

        layout = QtWidgets.QVBoxLayout()

        label_layout = QtWidgets.QHBoxLayout()

        amount_label = QtWidgets.QLabel(str(amount))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        plural = ' is'
        if amount > 1:
            plural = 's are'
        label = QtWidgets.QLabel(
            ' item{} currently selected.'.format(plural))
        question_label = QtWidgets.QLabel(
            'What do you want to do about the selection?')

        label_layout.addStretch()
        label_layout.addWidget(amount_label)
        label_layout.addWidget(label)
        label_layout.addStretch()

        question_layout = QtWidgets.QHBoxLayout()
        question_layout.addStretch()
        question_layout.addWidget(question_label)
        question_layout.addStretch()

        callbacks = (
            (self.ignore_selection, 'lightblue'),
            (self.create_at_center, 'lime'),
            (self.create_for_each, 'yellow'),
            (self.cancel, 'tomato')
        )
        h_layout = QtWidgets.QHBoxLayout()
        for callback, color in callbacks:
            button = QtWidgets.QPushButton(
                ui_tools.get_name_from_callback(callback))
            button.clicked.connect(callback)
            button.setToolTip(ui_tools.get_tool_tip(callback))
            button.setStyleSheet('QPushButton {color: %s}' % (color))
            h_layout.addWidget(button)

        layout.addLayout(label_layout)
        layout.addLayout(question_layout)
        layout.addLayout(h_layout)
        self.setLayout(layout)

    def ignore_selection(self):
        '''
            Ignore Selection and create a single item at the World's center
        '''
        self.done(1)

    def create_at_center(self):
        '''
            Create a single item at the center of all selected items
        '''
        self.done(2)

    def create_for_each(self):
        '''
            Create and place one new items for each of the currently selected
            items
        '''
        self.done(3)

    def cancel(self):
        '''
            Cancel items creation
        '''
        self.reject()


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
            combo_box.activated.connect(callback)
            combo_box.setToolTip(ui_tools.get_tool_tip(callback))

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

        h_layout.addStretch()

        layout.addLayout(h_layout)

        for callback in (self.create_items, ):
            button = QtWidgets.QPushButton(
                ui_tools.get_name_from_callback(callback))
            button.clicked.connect(callback)
            layout.addWidget(button)

        layout.addStretch()
        self.setLayout(layout)

        self._initialize()

    def _update_hideable_widgets(self):
        for widget in self.hideable_widgets:
            widget.setEnabled(self.shape_type_combo_box.get() == 'nurbsCurve')

    def _initialize(self):
        logger = logging.getLogger('_initialize')
        logger.setLevel(logging.DEBUG)
        logger.debug(
            'self.model.transform_type_index: {}'.format(
                self.model.transform_type_index))
        self.transform_type_combo_box.setCurrentIndex(
            self.model.transform_type_index)
        self.shape_type_combo_box.setCurrentIndex(
            self.model.shape_type_index)
        self.shape_preset_combo_box.setCurrentIndex(
            self.model.shape_preset_index)
        self.shape_direction_combo_box.setCurrentIndex(
            self.model.shape_direction_index)
        self._update_hideable_widgets()

    def transform_type_activated(self, index):
        logger = logging.getLogger('transform_type_activated')
        logger.setLevel(logging.DEBUG)
        self.model.transform_type_index = index
        logger.debug(
            'self.model.transform_type_index: {}'.format(
                self.model.transform_type_index))

    def shape_type_activated(self, index):
        self.model.shape_type_index = index
        self._update_hideable_widgets()

    def shape_preset_activated(self, index):
        self.model.shape_preset_index = index
        print(self.model.__dict__)

    def shape_direction_activated(self, index):
        self.model.shape_direction_index = index
        print(self.model.__dict__)

    def create_items(self):
        transform_type = self.transform_type_combo_box.get()
        shape_type = self.shape_type_combo_box.get()
        shape_preset = self.shape_preset_combo_box.get()
        shape_direction = self.shape_direction_combo_box.get()

        logger = logging.getLogger('create_items')
        logger.setLevel(logging.DEBUG)

        logger.debug('-' * 80)
        logger.debug('transform_type: {}'.format(transform_type))
        logger.debug('shape_type: {}'.format(shape_type))
        logger.debug('shape_preset: {}'.format(shape_preset))
        logger.debug('shape_direction: {}'.format(shape_direction))
        logger.debug('-' * 80)

        self.controller.smart_create_items(
            transform_type=transform_type,
            shape_type=shape_type,
            shape_preset=shape_preset,
            shape_direction=shape_direction)


class CreateController(object):
    def __init__(self, model):
        super(CreateController, self).__init__()
        self.model = model
        self.view = CreateView(self, self.model)

    def smart_create_items(
            self,
            transform_type,
            shape_type,
            shape_preset,
            shape_direction):
        logger = logging.getLogger('smart_create_items')
        logger.setLevel(logging.DEBUG)

        logger.debug('-' * 80)
        logger.debug('transform_type: {}'.format(transform_type))
        logger.debug('shape_type: {}'.format(shape_type))
        logger.debug('shape_preset: {}'.format(shape_preset))
        logger.debug('shape_direction: {}'.format(shape_direction))
        logger.debug('-' * 80)

        selected_items = selection.get_selected_items()
        callbacks = (
            self.ignore_selection,
            self.create_at_center,
            self.create_for_each
        )
        if selected_items:
            new_dialog = Dialog(len(selected_items))
            print new_dialog
            user_choice = new_dialog.exec_()
            if not user_choice:
                LOGGER.warning('Aborted by user')
            else:
                callbacks[user_choice - 1]()

    def ignore_selection(self):
        logger = logging.getLogger('ignore_selection')
        logger.setLevel(logging.DEBUG)
        logger.info('start')

    def create_at_center(self):
        logger = logging.getLogger('create_at_center')
        logger.setLevel(logging.DEBUG)
        logger.info('start')

    def create_for_each(self):
        logger = logging.getLogger('create_for_each')
        logger.setLevel(logging.DEBUG)
        logger.info('start')

    def show(self):
        self.view.show()
