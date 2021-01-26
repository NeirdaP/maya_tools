import logging
from qtpy import QtWidgets, QtCore
from supa.lib.py_tools.qt import smart_dialogs, holders, smart_widgets as sw
from smks_core.utils.maya import shaders, shapes
# from supa.lib.py_tools.projects.BrawlStars import patches


class ShadersDialog(smart_dialogs.DockableDialog):
    ui_name = 'Shaders_Dialog'

    def __init__(self, parent=None):
        # self.model = model
        super(ShadersDialog, self).__init__(parent=parent)

        self.mesh_icon = sw.SmartIcon('mesh')
        # self.shape_icon = sw.SmartIcon('shape')
        self.shader_icon = sw.SmartIcon('shader')

        self.setLayout(QtWidgets.QVBoxLayout())

        self.shaded_geometry_holder = holders.SmartHolder(
            label=None,
            button_left=False,
            icon='mesh',
            item_type='mesh',
            multi=False,
            callback=self._list_shapes,
        )

        list_layout = QtWidgets.QGridLayout()
        self.shapes_list_wid = QtWidgets.QListWidget()
        self.shapes_list_wid.currentItemChanged.connect(self._list_shaders)
        self.shaders_list_wid = QtWidgets.QListWidget()
        for i, label in enumerate(['Shapes', 'Shaders']):
            label_wid = QtWidgets.QLabel(label)
            label_wid.setAlignment(QtCore.Qt.AlignCenter)
            list_layout.addWidget(label_wid, 0, i)
        list_layout.addWidget(self.shapes_list_wid, 1, 0)
        list_layout.addWidget(self.shaders_list_wid, 1, 1)

        self.layout().addWidget(QtWidgets.QLabel('Shaded Geometry'))
        self.layout().addWidget(self.shaded_geometry_holder)
        self.layout().addLayout(list_layout)
        self.layout().addWidget(sw.SmartButton(
            self._restore_shaders, icon=sw.SmartIcon('restore_shaders')))
        self.layout().addStretch(1)
        self.setMinimumWidth(600)

    @property
    def selected_shaded_geometry(self):
        return self.shaded_geometry_holder.get()

    @property
    def selection_shapes(self):
        return self.selected_shaded_geometry.getShapes()

    @property
    def selected_shape(self):
        return self.selection_shapes[self.shapes_list_wid.currentRow()]

    @property
    def selection_shaders(self):
        return shaders.get_assigned_shaders(self.selected_shape)

    def _list_shapes(self):
        logging.info("Listing {}'s shapes...".format(
            self.selected_shaded_geometry))
        logging.info('self.selection_shapes: {}'.format(self.selection_shapes))
        self.shapes_list_wid.clear()
        if self.selection_shapes:
            for shape in self.selection_shapes:
                self.shapes_list_wid.addItem(
                    QtWidgets.QListWidgetItem(
                        self.mesh_icon, str('{}{}'.format(
                            shape,
                            ' (Intermediate)' * shapes.get_intermediate_state(
                                shape)))))

    def _list_shaders(self):
        logging.info("Listing {}'s shaders...".format(self.selected_shape))
        self.shaders_list_wid.clear()
        if self.selection_shaders:
            for shader in self.selection_shaders:
                self.shaders_list_wid.addItem(
                    QtWidgets.QListWidgetItem(
                        self.shader_icon, str('{} ({})'.format(
                            shader, shader.type()))))

    def _restore_shaders(self):
        logging.info('Restoring shaders...')
