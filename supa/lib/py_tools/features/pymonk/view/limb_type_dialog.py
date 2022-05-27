from qtpy import QtWidgets
from supa.lib.py_tools.features.pymonk.model.character.limbs import \
    LIMB_TYPES


class LimbTypeDialog(QtWidgets.QDialog):

    def __init__(self, *args, **kwargs):
        super(LimbTypeDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())

        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_filter)

        self.limb_types_list = QtWidgets.QListWidget()

        self.layout().addWidget(self.search_bar)
        self.layout().addWidget(self.limb_types_list)

        self.limb_types_list.addItems(self.limb_types)

    @property
    def limb_types(self):
        return LIMB_TYPES

    def _update_filter(self, search):
        self.limb_types_list.clear()
        for item in self.limb_types:
            if search in item:
                self.limb_types_list.addItem(item)
