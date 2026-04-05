from qtpy.QtWidgets import QGridLayout, QComboBox, QLineEdit, QLabel


class ItemTypeLayout(QGridLayout):
    def __init__(self):
        super().__init__()

        self._item_type_combo_box = QComboBox()
        self.items = ['None', 'Auto', 'Custom']
        self._item_type_combo_box.addItems(self.items)
        self._item_type_combo_box.setCurrentIndex(1)
        self._item_type_combo_box.setToolTip(
            'Automatically add a item_type to newly created items')
        self._item_type_combo_box.activated.connect(self.update)
        # self._item_type_combo_box.setChecked(True)
        self._item_type_line_edit = QLineEdit()
        self._item_type_particle_line_edit = QLineEdit()

        settings = [
            ('Naming Mode', self._item_type_combo_box),
            ('Item Type', self._item_type_line_edit),
            ('Item Type Particle', self._item_type_particle_line_edit),
        ]
        for column, (label, widget) in enumerate(settings):
            for row in range(2):
                self.addWidget(
                    widget if row else QLabel(label), row, column)
        # self.addWidget(QtWidgets.QLabel('Naming Mode'), 0, 0)
        # self.addWidget(self._item_type_combo_box, 1, 0)
        # self.addWidget(QtWidgets.QLabel('Item Type'), 0, 1)
        # self.addWidget(self._item_type_line_edit, 1, 1)
        # self.addWidget(QtWidgets.QLabel('Item Type Particle'), 0, 2)
        # self.addWidget(self._item_type_particle_line_edit, 1, 2)

    @property
    def auto_item_type(self):
        return self._item_type_combo_box.currentIndex()

    @property
    def custom_item_type(self):
        return self._item_type_particle_line_edit.text()

    def update(self):
        current_index = self._item_type_combo_box.currentIndex()
        if current_index == 0:
            self._item_type_line_edit.setText('')
            self._item_type_particle_line_edit.setText('')
        elif current_index == 1:
            self._item_type_line_edit.setText(self.controller._get_item_type())
            self._item_type_particle_line_edit.setText(
                self.controller.get_item_type_particle())
        else:
            self._item_type_line_edit.setText('')
            self._item_type_particle_line_edit.setText('')

        self._item_type_particle_line_edit.setEnabled(current_index == 2)
