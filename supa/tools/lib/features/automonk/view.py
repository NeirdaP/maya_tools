"""Automonk View."""
import traceback
import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import dockable_ui, dialogs
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from .view_bank import char_editor, graph as graph_module, limb_editor


class View(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'AutomonkView'

    def __init__(self, controller, *args, **kwargs):
        """Create and Automonk View instance."""
        super(View, self).__init__(*args, **kwargs)

        self.controller = controller
        logging.debug('self.controller: {}'.format(self.controller))

        # Qt Interface
        layout = QtWidgets.QVBoxLayout()

        # Character Panel #####################################################
        select_layout = QtWidgets.QGridLayout()
        for i, stretch in enumerate([10, 80, 10]):
            select_layout.setColumnStretch(i, stretch)

        selected_char_label = QtWidgets.QLabel('Character')
        self.chars_combo_box = QtWidgets.QComboBox()
        self.chars_combo_box.currentIndexChanged[unicode].connect(
            self._set_selected_char)

        create_char_btn = sw.SmartButton(
            self._create_new_char, icon=sw.SmartIcon('new'))

        select_layout.addWidget(selected_char_label, 0, 0)
        select_layout.addWidget(self.chars_combo_box, 0, 1)
        select_layout.addWidget(create_char_btn, 0, 2)
        #######################################################################

        # Character Edit ######################################################
        self.char_edit_widget = QtWidgets.QWidget()
        edit_layout = QtWidgets.QHBoxLayout()
        edit_layout.setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        graph_layout = QtWidgets.QVBoxLayout()

        widgets = []
        for widget in (
                char_editor.CharEditor,
                graph_module.GraphWidget,
                limb_editor.LimbEditor,
                ):
            new_widget = widget(self.controller)
            widgets.append(new_widget)
        self.graph, limb_editor_widget, edit_widget = widgets

        graph_layout.addWidget(self.graph)
        graph_layout.addWidget(limb_editor_widget)
        # ----------------------------------------------------------------------

        edit_layout.addWidget(edit_widget)
        edit_layout.addLayout(graph_layout)

        self.char_edit_widget.setLayout(edit_layout)
        #######################################################################

        layout.addLayout(select_layout)
        layout.addWidget(self.char_edit_widget)

        self.setLayout(layout)

        self._initialize()

    # Private Methods #########################################################
    def _update_chars(self):
        """Update character instances combo box."""
        chars = self.controller.get_chars()
        self.chars_combo_box.clear()
        if chars:
            for char in chars:
                self.chars_combo_box.addItem(char)
        self._update_char_edit_widget_display()

    def _initialize(self):
        self._update_chars()

    def _update_char_edit_widget_display(self):
        chars = self.controller.get_chars()
        if chars:
            self.char_edit_widget.setEnabled(True)
        else:
            self.char_edit_widget.setEnabled(False)

    # Decorator ---------------------------------------------------------------
    def notify_user(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.info('Applying safe decorator to func: {}...'.format(func))
            try:
                func(*args, **kwargs)
            except Exception as e:
                logging.info('An Exception occured!')
                print '-' * 80
                traceback.print_exc()
                print '-' * 80
                error_dialog = dialogs.ErrorDialog(e.message)
                error_dialog.exec_()
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    # QPushButton clicked callbacks -------------------------------------------
    @notify_user
    def _create_new_char(self):
        """Create a new char instance."""
        asset = self.controller.get_asset()
        name_dialog = dialogs.NameInputDialog(name=asset, parent=self)
        if name_dialog.exec_():
            self.controller.create_char(name_dialog.textValue())

    def _set_selected_char(self):
        """Update current character from selected character in combo box."""
        self.draw_char()

    # Public Methods ##########################################################
    def get_selected_char_name(self):
        return self.chars_combo_box.currentText()

    def draw_char(self):
        """Draw selected Character."""
        self.graph.draw_char(self.get_selected_char_name())

    def get_selected_limb_instances(self):
        return self.graph.get_selected_limb_instances()
