class ShapeSelector(QtWidgets.QGroupBox):
    def __init__(self, item_type, *args, **kwargs):
        super(ShapeSelector, self).__init__(
            '{} Item'.format(item_type.capitalize()), *args, **kwargs)
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)

        self.transform_holder = holders.SmartHolder(
            # label='{} item'.format(item_type),
            icon='select',
            item_type='transform',
            callback=self._update_shapes,
        )
        self.shapes_combo_box = QtWidgets.QComboBox()
        self.shapes_combo_box.currentIndexChanged.connect(self._select_shape)

        for widget in (self.transform_holder, self.shapes_combo_box):
            layout.addWidget(widget)

        self.setLayout(layout)

    @property
    def transform(self):
        return self.transform_holder.get()

    @property
    def shapes(self):
        return shapes.get_shapes(self.transform)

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
        selection.select_items([self.selected_shape, ])