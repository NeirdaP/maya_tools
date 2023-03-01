from qtpy import QtWidgets
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCDialog
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCWidget
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.utils.python.properties import ctrl_property


class BendAndStretchDialog(AbstractMVCDialog):
    ui_name = 'Bend And Stretch Dialog'
    icon_name = 'bend_dialog'

    def __init__(self, *args, **kwargs):
        super(BendAndStretchDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = BendAndStretchWidget()
        self.layout().addWidget(self.widget)


class BendAndStretchWidget(AbstractMVCWidget):
    def __init__(self, *args, **kwargs):
        super(BendAndStretchWidget, self).__init__(*args, **kwargs)

        self.setLayout(QtWidgets.QHBoxLayout())

        self.splits_field = QtWidgets.QSpinBox()
        self.add_bend_and_stretch_btn = sw.SmartButton(icon=sw.SmartIcon(
            'bend'))

        # layout.addLayout(splits_layout)
        self.layout().addWidget(QtWidgets.QLabel('Splits'))
        self.layout().addWidget(self.splits_field)
        self.layout().addWidget(self.add_bend_and_stretch_btn)

        self.layout().addStretch()

    bend_splits = ctrl_property('bend_splits', 5)

    @property
    def splits(self):
        return self.splits_field.value()

    def _set_bend_splits(self, value):
        self.bend_splits = value

    def set_controller(self, controller):
        self._controller = controller

        self.splits_field.setValue(self.bend_splits)
        self.splits_field.valueChanged.connect(self._set_bend_splits)
        self.add_bend_and_stretch_btn.subscribe(
            self.controller.add_bend_and_stretch)

