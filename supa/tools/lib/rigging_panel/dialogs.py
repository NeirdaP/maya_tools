from qtpy import QtWidgets
from supa.tools.lib.ui.tools import ui_tools

reload(ui_tools)


class SelectionDialog(QtWidgets.QDialog):
    def __init__(self, amount, parent=None):
        super(SelectionDialog, self).__init__(parent=parent)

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
            Create and place one new item for each of the currently selected
            items
        '''
        self.done(3)

    def cancel(self):
        '''
            Cancel items creation
        '''
        self.reject()
