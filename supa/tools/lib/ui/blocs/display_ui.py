from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import display

# reload(dialogs)
reload(selection)
reload(display)


class DisplayUi(QtWidgets.QGroupBox):
    def __init__(self, title='Display', model=None, parent=None):

        super(DisplayUi, self).__init__(title, parent=parent)

        self.model = model

        # Rivets --------------------------------------------------------------
        main_layout = QtWidgets.QHBoxLayout()
        self.setLayout(main_layout)

        button_settings = (
            ('hide', self._hide_local_rotation_axes_button_clicked),
            ('show', self._show_local_rotation_axes_button_clicked))
        for label, callback in button_settings:
            button = QtWidgets.QPushButton(label)
            button.clicked.connect(callback)
            main_layout.addWidget(button)

    def _hide_local_rotation_axes_button_clicked(self):
        selected_items = selection.get_selected_transforms()
        display.hide_items_local_rotation_axes(selected_items)

    def _show_local_rotation_axes_button_clicked(self):
        selected_items = selection.get_selected_transforms()
        display.show_items_local_rotation_axes(selected_items)
