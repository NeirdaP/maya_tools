import os
import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.maya import selection, shapes
from supa.tools.lib.py_tools.rigging import script_curve, shapes_lib_manager

# reload(dialogs)
# reload(selection)
# reload(shapes)
# reload(script_curve)
# reload(shapes_lib_manager)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)

current_file_path = os.path.abspath(__file__)
LOGGER.debug('current_file_path: {}'.format(current_file_path))

current_file_path_parts = current_file_path.split(os.path.sep)
LOGGER.debug('current_file_path_parts: {}'.format(current_file_path_parts))

current_file_dir = os.path.sep.join(current_file_path_parts[:-1])
LOGGER.debug('current_file_dir: {}'.format(current_file_dir))

script_icon_path = os.path.join(
    current_file_dir, '_icons', 'generic',
    'script_icon.png')


class ResizeControllerUi(QtWidgets.QWidget):
    @staticmethod
    def _update_button_style(button, checked, color):
        color_style = ''
        if checked:
            color_style = 'color: {}'.format(color)
        button.setStyleSheet('QPushButton { %s }' % color_style)

    def __init__(self, parent=None):

        super(ResizeControllerUi, self).__init__(parent=parent)

        self.blue_color = QtGui.QColor(255, 200, 0)
        self.yellow_color = QtGui.QColor(0, 200, 255)

        self.default_value = 100

        self.x_button = None
        self.y_button = None
        self.z_button = None

        layout = QtWidgets.QVBoxLayout()

        label = QtWidgets.QLabel('Resize on:')

        resize_layout = QtWidgets.QHBoxLayout()

        axes_layout = QtWidgets.QHBoxLayout()

        axes_layout.addWidget(label)

        axes_layout.addStretch()
        callbacks = (
            self.x_pressed,
            self.y_pressed,
            self.z_pressed
        )
        buttons = []
        for callback in callbacks:
            axis = callback.__name__.split('_')[0].capitalize()
            button = QtWidgets.QPushButton(axis)
            button.setCheckable(True)
            axes_layout.addWidget(button)
            buttons.append(button)
        axes_layout.addStretch()
        self.x_button, self.y_button, self.z_button = buttons
        for button, callback in zip(buttons, callbacks):
            button.toggled.connect(callback)
            button.setChecked(True)

        min_button = QtWidgets.QPushButton('-')
        min_button.setMaximumWidth(20)
        min_button.clicked.connect(self.min_button_clicked)
        plus_button = QtWidgets.QPushButton('+')
        plus_button.clicked.connect(self.plus_button_clicked)
        plus_button.setMaximumWidth(20)

        min_button.setStyleSheet('QPushButton { color: lightBlue }')
        plus_button.setStyleSheet('QPushButton { color: yellow }')

        self.size_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.size_slider.setRange(0, self.default_value * 2)
        self.size_slider.setValue(self.default_value)
        self.size_slider.setTickInterval(50)
        self.size_slider.setTickPosition(QtWidgets.QSlider.TicksBelow)
        self.size_slider.valueChanged.connect(self._size_slider_value_changed)
        self.size_slider.sliderReleased.connect(self._size_slider_released)
        self.size_slider.setToolTip(
            "Drag right to increase and left to decrease selected controler's"
            " size")

        resize_layout.addWidget(min_button)
        resize_layout.addWidget(self.size_slider)
        resize_layout.addWidget(plus_button)

        layout.addLayout(axes_layout)
        layout.addLayout(resize_layout)

        self.setLayout(layout)

    def scale_selected_items(self, scale_value):
        logger = logging.getLogger('scale_selected_items')
        logger.setLevel(logging.DEBUG)
        selected_items = selection.get_selected_items()
        buttons = (self.x_button, self.y_button, self.z_button)

        scale_values = (scale_value, scale_value, scale_value)
        logger.info('scale_values (old): {}'.format(scale_values))

        scale_values = [
            (1 - b.isChecked()) + scale_value * b.isChecked() for b in buttons]
        logger.info('scale_values (new): {}'.format(scale_values))

        for item in selected_items:
            shapes.scale_shapes(item, scale=scale_values)
        selection.select_items(selected_items)

    def _size_slider_value_changed(self):
        logger = logging.getLogger('_size_slider_value_changed')
        logger.setLevel(logging.INFO)

        value = float(self.size_slider.value()) / self.default_value
        logger.debug('value: {}'.format(value))
        if value > 1:
            color = self.blue_color
            color.setAlpha((value - 1) * 255)
        else:
            color = self.yellow_color
            color.setAlpha((1 - value) * 255)
        palette = QtGui.QPalette(color, QtCore.Qt.darkGray)
        logger.debug('color: {}'.format(color.toRgb()))

        self.size_slider.setPalette(palette)

    def _size_slider_released(self):
        logger = logging.getLogger('_size_slider_released')
        logger.setLevel(logging.INFO)
        value = float(self.size_slider.value())
        logger.debug('value: {}'.format(value))
        scale_value = value / self.default_value
        self.scale_selected_items(scale_value)

        self.size_slider.setValue(self.default_value)

    def min_button_clicked(self):
        self.scale_selected_items(.99)

    def plus_button_clicked(self):
        self.scale_selected_items(1.01)

    def x_pressed(self, checked):
        LOGGER.debug('checked: {}'.format(checked))
        self._update_button_style(self.x_button, checked, 'red')
    def y_pressed(self, checked):
        LOGGER.debug('checked: {}'.format(checked))
        self._update_button_style(self.y_button, checked, 'lime')

    def z_pressed(self, checked):
        LOGGER.debug('checked: {}'.format(checked))
        self._update_button_style(self.z_button, checked, 'blue')
