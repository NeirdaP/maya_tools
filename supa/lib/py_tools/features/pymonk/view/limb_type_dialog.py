from qtpy import QtWidgets
from smks_core.logging import LOGGER
from supa.lib.py_tools.qt import smart_widgets as sw
from .dialogs import SelectDialog


class LimbTypeDialog(QtWidgets.QDialog):

    def __init__(self, limb_types, *args, **kwargs):
        super(LimbTypeDialog, self).__init__(*args, **kwargs)
        self._limb_types = limb_types
        self.setWindowTitle('Choose new Limb Type')

        self.setLayout(QtWidgets.QVBoxLayout())

        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_filter)

        self.limb_types_list = QtWidgets.QListWidget()

        self.layout().addWidget(self.search_bar)
        self.layout().addWidget(self.limb_types_list)

        self.limb_types_list.addItems(self.limb_types)

        button = sw.SmartButton(self._add_selected_limb_type)
        self.layout().addWidget(button)

    @property
    def limb_types(self):
        return self._limb_types

    def _add_selected_limb_type(self):
        # return self.limb_types_list.currentItem()
        item = self.limb_types_list.currentItem()
        LOGGER.info('item: {} ({})'.format(item, type(item)))
        limb_type = item.text()
        LOGGER.info('limb_type: {} ({})'.format(limb_type, type(limb_type)))
        self.setResult(self.limb_types.index(limb_type))
        LOGGER.info('self.result(): {}'.format(self.result()))
        self.done(self.limb_types.index(limb_type))

    def _update_filter(self, search):
        self.limb_types_list.clear()
        for item in self.limb_types:
            if search in item:
                self.limb_types_list.addItem(item)
