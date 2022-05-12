from qtpy import QtWidgets
from supa.lib.py_tools.qt import DockableDialog


class MyWidget(DockableDialog):
    def __init__(self):
        super(MyWidget, self).__init__()

        # my_first_widget = QtWidgets.QWidget()

        self.setLayout(QtWidgets.QVBoxLayout())

        #####self.wire_name_label = QtWidgets.QLabel('blibli')

        self.my_first_line_edit = QtWidgets.QLineEdit()
        self.my_first_line_edit.editingFinished.connect(self._my_line_callback)


        my_first_button = QtWidgets.QPushButton('My First Button')
        my_first_button.clicked.connect(self._my_first_callback)

        self.my_data_dict = {
            'Raph': 'il est trop fort',
            'Anys': 'il est trop fort',
            'Alise': 'elle est trop forte',
            'Rox': 'elle est trop forte',
            'Elodie': 'elle est trop forte'
        }

        my_first_combo_box = QtWidgets.QComboBox()
        my_first_combo_box.addItems(['Raph', 'Anys', 'Alise', 'Rox', 'Elodie'])
        my_first_combo_box.currentIndexChanged[unicode].connect(
            self._my_combo_box_callback)

        self.layout().addWidget(self.my_first_line_edit)
        self.layout().addWidget(my_first_combo_box)
        self.layout().addWidget(my_first_button)


    def _my_first_callback(self):
        print('Button was clicked')

    def _my_combo_box_callback(self, lolilol):
        print(lolilol)
        print(self.my_data_dict.get(lolilol))

    def _my_line_callback(self):
        text_from_widget = self.my_first_line_edit.text()
        print(text_from_widget)