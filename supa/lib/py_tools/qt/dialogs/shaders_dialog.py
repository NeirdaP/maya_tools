import logging
from qtpy import QtWidgets, QtCore, QtGui
from supa.lib.py_tools.qt import smart_dialogs, holders, smart_widgets as sw
from smks_core.utils.maya import shaders, shapes

SPACE = ' ' * 4


class ShapeItem(QtWidgets.QListWidgetItem):
    """QListWidgetITem that represents a Maya Shape node"""

    @property
    def icon(self):
        if shapes.get_intermediate_state(self.shape):
            if self.ghost:
                icon = self.ghost_shape_icon
            else:
                icon = self.intermediate_shape_icon
        else:
            icon = self.mesh_icon

        if self.shader in self.assigned_shaders:
            icon.set_color(QtGui.QColor(QtCore.Qt.yellow))
        return icon

    def __init__(self, shape, *args, **kwargs):

        super(ShapeItem, self).__init__(str(shape), *args, **kwargs)
        self.mesh_icon = sw.SmartIcon('mesh')
        self.ghost_shape_icon = sw.SmartIcon('ghost_shape')
        self.intermediate_shape_icon = sw.SmartIcon('intermediate_shape')
        self.shape = shape
        self.intermediate = False
        self.ghost = False
        self.shader = None
        self.assigned_shaders = []
        self.setIcon(self.icon)


class ShaderItem(QtWidgets.QListWidgetItem):
    """QListWidgetITem that represents a Maya Shader node"""

    @property
    def icon(self):
        icon = self.shader_icon
        if self.shape in self.shaded_shapes:
            icon.set_color(QtGui.QColor(QtCore.Qt.yellow))
        return icon

    def __init__(self, shader, *args, **kwargs):

        super(ShaderItem, self).__init__(str(shader), *args, **kwargs)
        self.shader_icon = sw.SmartIcon('shader')
        self.assigned_shader_icon = sw.SmartIcon('assigned_shader')
        self.shader = shader
        self.shaded_shapes = []
        self.shape = None

        self.setIcon(self.icon)


class ShadersDialog(smart_dialogs.DockableDialog):
    ui_name = 'Shaders_Dialog'

    def __init__(self, parent=None):
        # self.model = model
        super(ShadersDialog, self).__init__(parent=parent)

        self.shader_items = []
        self.shape_items = []
        self.shader_icon = sw.SmartIcon('shader')

        self.warning_icon = sw.SmartIcon('warning')

        self.setWindowIcon(self.shader_icon)
        self.setLayout(QtWidgets.QVBoxLayout())

        self.shaded_geometry_holder = holders.SmartHolder(
            label=None,
            button_left=False,
            icon='mesh',
            item_type='mesh',
            multi=False,
            callback=self._updates_lists,
        )

        list_layout = QtWidgets.QGridLayout()
        self.shapes_list_wid = QtWidgets.QListWidget()
        # self.shapes_list_wid.currentRowChanged.connect(
        #     self._select_shaders_from_shape)
        self.shaders_list_wid = QtWidgets.QListWidget()
        # self.shaders_list_wid.currentRowChanged.connect(
        #     self._select_shapes_from_shader)
        # self.shaders_list_wid.currentItemChanged.connect(
        #     self._highlight_shapes_from_shader)
        for i, label in enumerate(['Shapes', 'Shaders']):
            label_wid = QtWidgets.QLabel(label)
            label_wid.setAlignment(QtCore.Qt.AlignCenter)
            list_layout.addWidget(label_wid, 0, i)
        list_layout.addWidget(self.shapes_list_wid, 1, 0)
        list_layout.addWidget(self.shaders_list_wid, 1, 1)

        diagnosis_layout = QtWidgets.QGridLayout()
        diagnosis_icon_layout = QtWidgets.QVBoxLayout()
        self.diagnosis_icon = sw.IconWidget()
        diagnosis_icon_layout.addWidget(self.diagnosis_icon)
        diagnosis_icon_layout.addStretch()
        self.diagnosis_label = QtWidgets.QLabel()
        self.diagnosis_label.setWordWrap(True)
        diagnosis_layout.addLayout(diagnosis_icon_layout, 0, 0)
        diagnosis_layout.addWidget(self.diagnosis_label, 0, 1)
        diagnosis_layout.setColumnStretch(1, 1)

        self.layout().addWidget(QtWidgets.QLabel('Shaded Geometry'))
        self.layout().addWidget(self.shaded_geometry_holder)
        self.layout().addLayout(list_layout)
        self.layout().addLayout(diagnosis_layout)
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
    def ghost_shapes(self):
        return shapes.get_ghost_shapes(self.selected_shaded_geometry)

    @property
    def selected_shape(self):
        return self.selection_shapes[self.shapes_list_wid.currentRow()]

    @property
    def selected_shader(self):
        return self.shaders[self.shaders_list_wid.currentRow()]

    def _update_diagnosis(self, message):
        self.diagnosis_icon.setIcon(self.warning_icon)
        self.diagnosis_label.setText(message)

    def _updates_lists(self):
        logging.info("Listing {}'s shapes...".format(
            self.selected_shaded_geometry))
        logging.info('self.selection_shapes: {}'.format(self.selection_shapes))
        self.shapes_list_wid.clear()
        self.shaders_list_wid.clear()
        self.shaders = []
        face_assignation = False
        if self.selection_shapes:
            for shape in self.selection_shapes:
                shape_item = ShapeItem(shape)
                shape_item.assigned_shaders = shaders.get_assigned_shaders(
                    shape)
                self.shapes_list_wid.addItem(shape_item)
                self.shape_items.append(shape_item)

                # self.shaders_dict[str(shape)] = assigned_shaders

                if shape_item.assigned_shaders:
                    if len(shape_item.assigned_shaders) > 1:
                        face_assignation = True
                    for assigned_shader in shape_item.assigned_shaders:
                        # if self.shapes_dict.get(
                        #         str(assigned_shader), None) is None:
                        #     self.shapes_dict[str(assigned_shader)] = []
                        # self.shapes_dict[str(assigned_shader)].append(shape)
                        if assigned_shader not in self.shaders:
                            self.shaders.append(assigned_shader)

        if self.shaders:
            for shader in self.shaders:
                shader_item = ShaderItem(shader)
                self.shaders_list_wid.addItem(shader_item)
                self.shader_items.append(shader_item)
            message = ''
            if len(self.shaders) > 1:
                message += (
                    'More than one shader has been found on various shapes.\n'
                    'Please make sure that only the correct shader is assigned'
                    .format(self.selected_shaded_geometry))

            if face_assignation:
                face_assignation_message = (
                    'More than one shader has been found connected to a single'
                    ' shape while face shading assignation is forbidden.\n'
                    'Please refer to your lead.')
                if message:
                    message += face_assignation_message
                else:
                    message = face_assignation_message

            self._update_diagnosis(message)

        # logging.debug('shaders_dict:')
        # for items in self.shaders_dict.iteritems():
        #     logging.debug('{}{}: {}'.format(SPACE, *items))

        # logging.debug('shapes_dict:')
        # for items in self.shapes_dict.iteritems():
        #     logging.debug('{}{}: {}'.format(SPACE, *items))

    # def _hilight_shaders_from_shape(self, row):
    #     """automatically select shaders that are assigned to selected shape."""
    #     logging.info('shaders_dict:')
    #     for items in self.shaders_dict.iteritems():
    #         logging.info('{}{}: {}'.format(SPACE, *items))

    #     logging.info('shaders: {}'.format(
    #         str(self.selected_shape),
    #         self.shaders_dict.get(str(self.selected_shape))))
    #     shader_index =
    #     # self.shaders_list_wid.setCurrentItem(0)
    #     self.shaders_list_wid.setCurrentRow(shader_index)

    # def _highlight_shapes_from_shader(self, item):
    #     """automatically select shapes that are shaded by selected shader."""
    #     logging.info('shapes_dict:')
    #     for items in self.shapes_dict.iteritems():
    #         logging.info('{}{}: {}'.format(SPACE, *items))

    #     logging.info('shapes ({}): {}'.format(
    #         str(self.selected_shader), self.shapes_dict.get(
    #             str(self.selected_shader))))
    #     shape_index =
    #     # self.shapes_list_wid.setCurrentItem(0)
    #     self.shapes_list_wid.setCurrentRow(shape_index)

    def _restore_shaders(self):
        logging.info('Restoring shaders...')
