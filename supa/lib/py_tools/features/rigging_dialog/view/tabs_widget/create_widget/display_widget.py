from qtpy import QtWidgets

from supa.lib.py_tools.qt import utils, smart_widgets as sw


class DisplayWidget(QtWidgets.QWidget):
    """Joints Tools."""

    def __init__(self, parent=None):
        """Constructor."""
        super(DisplayWidget, self).__init__(parent=parent)

        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        h_layout = QtWidgets.QHBoxLayout()

        self.draw_style_combo_box = QtWidgets.QComboBox()
        self.draw_style_combo_box.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        self.draw_style_combo_box.addItems(('Bone', 'Multi-child as Box',
                                           'None'))

        h_layout.addWidget(self.draw_style_combo_box)


        self.jo_on_btn = sw.SmartButton(
            icon=sw.SmartIcon('joint_orient_on'), label=False)
        self.jo_off_btn = sw.SmartButton(
            icon=sw.SmartIcon('joint_orient_off'), label=False)
        self.la_on_btn = sw.SmartButton(
            icon=sw.SmartIcon('local_axes_on'), label=False)
        self.la_off_btn = sw.SmartButton(
            icon=sw.SmartIcon('local_axes_off'), label=False)
        self.ro_btn = sw.SmartButton(
            icon=sw.SmartIcon('rotate_order'), label=False)
        self.normal_display_btn = sw.SmartButton(
            icon=sw.SmartIcon('normal_display'), label=False)
        self.template_display_btn = sw.SmartButton(
            icon=sw.SmartIcon('template_display'), label=False)
        self.reference_display_btn = sw.SmartButton(
            icon=sw.SmartIcon('reference_display'), label=False)

        settings = (
            (self.jo_on_btn, self.jo_off_btn),
            (self.la_on_btn, self.la_off_btn),
            (self.ro_btn, ),
            (
                self.normal_display_btn,
                self.template_display_btn,
                self.reference_display_btn,
            ),
        )

        for i, sub_group in enumerate(settings):
            btn_layout = QtWidgets.QHBoxLayout()
            btn_layout.setSpacing(0)
            h_layout.addLayout(btn_layout)
            for button in sub_group:
                btn_layout.addWidget(button)

        self.layout().addLayout(h_layout)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        callback = self.controller.set_draw_style
        self.draw_style_combo_box.activated.connect(callback)
        self.draw_style_combo_box.setToolTip(utils.get_tool_tip(callback))

        self.jo_on_btn.subscribe(self.controller.show_jo)
        self.jo_off_btn.subscribe(self.controller.hide_jo)
        self.la_on_btn.subscribe(self.controller.show_laxis)
        self.la_off_btn.subscribe(self.controller.hide_laxis)
        self.ro_btn.subscribe(self.controller.show_ro)
        self.normal_display_btn.subscribe(self.controller.set_normal_display)
        self.template_display_btn.subscribe(
            self.controller.set_template_display)
        self.reference_display_btn.subscribe(
            self.controller.set_reference_display)
