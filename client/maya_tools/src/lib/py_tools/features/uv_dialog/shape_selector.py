from qtpy.QtWidgets import QGroupBox, QVBoxLayout, QComboBox

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.selection import select_items
from smks_core.src.pymel.core.nodes.dag.shapes.utils import get_shapes
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget


class ShapeSelector(QGroupBox):
    def __init__(self, item_type, *args, **kwargs):
        super().__init__(f'{item_type.capitalize()} Item', *args, **kwargs)
        layout = QVBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)

        self.transform_holder = ItemInputWidget(
            # label='{} item'.format(item_type),
            icon='select',
            transform_type='transform',
            callback=self._update_shapes,
        )
        self.shapes_combo_box = QComboBox()
        self.shapes_combo_box.currentIndexChanged.connect(self._select_shape)

        for widget in (self.transform_holder, self.shapes_combo_box):
            layout.addWidget(widget)

        self.setLayout(layout)

    @property
    def transform(self):
        return self.transform_holder.get()

    @property
    def shapes(self):
        return get_shapes(self.transform)

    @property
    def shapes_short(self):
        return [_.split('|')[-1] for _ in self.shapes]

    @property
    def selected_shape(self):
        selected_shape = self.shapes[self.shapes_combo_box.currentIndex()]
        LOGGER.debug('selected_shape: {}'.format(selected_shape))
        return selected_shape

    def _update_shapes(self):
        self.shapes_combo_box.clear()
        self.shapes_combo_box.addItems(self.shapes_short)

    def _select_shape(self):
        select_items([self.selected_shape, ])
