import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import animation, scene

# reload(animation)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class TimeOffsetUiModel(object):
    def __init__(self):
        super(TimeOffsetUiModel, self).__init__()
        self.offset_time_range = True


class TimeOffsetUi(QtWidgets.QWidget):

    def __init__(self, model, parent=None):
        super(TimeOffsetUi, self).__init__(parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        frames_layout = QtWidgets.QGridLayout()

        # QLabels
        old_tooltip = 'Current frame you want to decay'
        old_frame_label = QtWidgets.QLabel('Old')
        old_frame_label.setToolTip(old_tooltip)
        old_frame_label.setAlignment(QtCore.Qt.AlignCenter)

        new_tooltip = 'New Frame you want to put the Old frame at'
        new_frame_label = QtWidgets.QLabel('New')
        new_frame_label.setToolTip(new_tooltip)
        new_frame_label.setAlignment(QtCore.Qt.AlignCenter)

        offset_tooltip = 'Time Offset Value (in Frames)'
        offset_label = QtWidgets.QLabel('Offset')
        offset_label.setToolTip(offset_tooltip)
        offset_label.setAlignment(QtCore.Qt.AlignCenter)
        offset_label.setDisabled(True)

        # QLineEdits
        if self.model.allow_inter_frames:
            validator = QtGui.QDoubleValidator()
            validator.setDecimals(2)
        else:
            validator = QtGui.QIntValidator()
        self.old_frame_line = QtWidgets.QLineEdit('1')
        self.old_frame_line.setToolTip(old_tooltip)
        self.old_frame_line.setValidator(validator)
        self.old_frame_line.textChanged.connect(self.old_frame_changed)

        self.new_frame_line = QtWidgets.QLineEdit('1')
        self.new_frame_line.setToolTip(new_tooltip)
        self.new_frame_line.setValidator(validator)
        self.new_frame_line.textChanged.connect(self.new_frame_changed)

        callback = self.offset_time_range
        update_scene_range_layout = QtWidgets.QHBoxLayout()
        name_parts = callback.__name__.split('_')
        nice_name = ' '.join([n.capitalize() for n in name_parts])
        update_scene_range_label = QtWidgets.QLabel(nice_name)
        update_scene_range_check_box = QtWidgets.QCheckBox()
        update_scene_range_check_box.setChecked(self.model.offset_time_range)
        update_scene_range_check_box.stateChanged.connect(callback)

        update_scene_range_layout.addWidget(update_scene_range_check_box)
        update_scene_range_layout.addWidget(update_scene_range_label)
        update_scene_range_layout.addStretch()

        button = QtWidgets.QPushButton('Apply Time Offset')
        button.clicked.connect(self.apply_time_offset_button_clicked)
        button.setToolTip(self.apply_time_offset_button_clicked.__doc__)

        self.offset_line = QtWidgets.QLineEdit()
        self.offset_line.setToolTip(offset_tooltip)
        self.offset_line.setDisabled(True)

        frames_layout.addWidget(old_frame_label, 0, 0)
        frames_layout.addWidget(new_frame_label, 0, 1)
        frames_layout.addWidget(offset_label, 0, 2)

        frames_layout.addWidget(self.old_frame_line, 1, 0)
        frames_layout.addWidget(self.new_frame_line, 1, 1)
        frames_layout.addWidget(self.offset_line, 1, 2)

        layout.addLayout(frames_layout)
        layout.addLayout(update_scene_range_layout)
        layout.addWidget(button)

        self.setLayout(layout)

        self.initialize()

    def initialize(self):
        self.old_frame_line.setText(str(self.model.old_frame))
        self.new_frame_line.setText(str(self.model.new_frame))
        self.update_offset()

    def old_frame_changed(self, text):
        if text:
            self.model.old_frame = int(text)
        else:
            self.model.old_frame = 0
        self.update_offset()

    def new_frame_changed(self, text):
        if text:
            self.model.new_frame = int(text)
        else:
            self.model.new_frame = 0
        self.update_offset()

    def update_offset(self):
        offset_value = self.model.new_frame - self.model.old_frame
        plural = False
        if offset_value > 1:
            plural = True
        LOGGER.info(
            'Time Offset is now of {} frame{}..'.format(
                offset_value, 's' * plural))
        self.offset_line.setText(str(offset_value))

    def offset_time_range(self, state):
        logger = logging.getLogger('offset_time_range')
        logger.setLevel(logging.DEBUG)

        self.model.offset_time_range = state
        logger.debug(
            'self.model.offset_time_range: {}'.format(
                self.model.offset_time_range))

    def apply_time_offset_button_clicked(self):
        '''
        Applies a time offset to every animation curve in the scene
        '''
        offset_value = float(self.offset_line.text())
        plural = False
        if offset_value > 1:
            plural = True

        # Get animation curves
        animation_curves = animation.get_anim_curves()
        if animation_curves:
            curves_plural = False
            if len(animation_curves) > 1:
                curves_plural = True
            LOGGER.info(
                'Applying a {} frame{} offset on {} animation curve{}..'
                .format(
                    offset_value,
                    's' * plural,
                    len(animation_curves),
                    's' * curves_plural))
            animation.offset_anim_curves(animation_curves, offset_value)
            if self.model.offset_time_range:
                scene.offset_time_range(offset_value)
        else:
            LOGGER.warning(
                'No animation curve could be found in the current scene.')
