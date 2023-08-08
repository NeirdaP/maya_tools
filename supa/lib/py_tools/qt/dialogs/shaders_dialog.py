from qtpy import QtCore
from qtpy.QtWidgets import QDialog, QVBoxLayout, QLabel, QListWidget, QWidget, \
    QHBoxLayout, QPushButton, QListWidgetItem, QGridLayout

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import smart_dialogs
from smks_core.utils.maya import shaders, shapes
from smks_core.exceptions import ReferencedShadingError
from smks_core.utils.maya import pymel_tools
from smks_core.rigging import shaders as rig_shaders


class Dialog(QDialog):
    def __init__(self, shaders, message='', *args, **kwargs):
        super(Dialog, self).__init__(*args, **kwargs)

        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)
        self.setModal(True)

        # self.setStyleSheet(Style.get_style(font='bold'))

        self.setLayout(QVBoxLayout())

        # Label
        label = QLabel(message)
        self.layout().addWidget(label)

        self.shaders_list_wid = QListWidget()
        # self.shaders_list_wid.addItems(shaders)
        if type(shaders) in (list, tuple):
            for shader in shaders:
                shader_item = ShaderItem(shader)
                # shader_item.shaded_shapes = shaded_shapes
                self.shaders_list_wid.addItem(shader_item)
                # self.shader_items.append(shader_item)
        else:
            self.shaders_list_wid.addItem(shaders)
        self.layout().addWidget(self.shaders_list_wid)

        # Buttons
        buttons_widget = QWidget()
        buttons_widget.setLayout(QHBoxLayout())
        self.layout().addWidget(buttons_widget)

        self.accept_button = QPushButton('Ok')
        self.accept_button.clicked.connect(self.ok_button_clicked)
        # self.accept_button.setStyleSheet(
        #     Style.get_style(
        #         bg_color='green', text_color='dark grey', font='bold'))

        self.reject_button = QPushButton('Cancel')
        self.reject_button.clicked.connect(self.reject)
        # self.reject_button.setStyleSheet(
        #     Style.get_style(
        #         bg_color='red', text_color='dark grey', font='bold'))

        buttons_widget.layout().addWidget(self.accept_button)

    def ok_button_clicked(self):
        # self.close()
        # self.accept
        self.done(self.shaders_list_wid.currentRow())

    def cancel_button_clicked(self):
        self.close()

    def closeEvent(self, event):
        self.done(-1)
        super(Dialog, self).closeEvent(event)


class ShapeItem(QListWidgetItem):
    """QListWidgetITem that represents a Maya Shape node"""

    @property
    def icon(self):
        if shapes.get_intermediate_state(self.shape):
            icon = self.ghost_shape_icon if self.ghost \
                else self.intermediate_shape_icon
        else:
            icon = self.mesh_icon

        for _ in self.assigned_shaders:
            if _ is self.shader:
                if shapes.get_intermediate_state(self.shape):
                    icon = self.ghost_shape_icon_y if self.ghost \
                        else self.intermediate_shape_icon_y
                else:
                    icon = self.mesh_icon_y
                # icon = self.yellow_icon
                # icon.set_color(QtGui.QColor(QtCore.Qt.yellow))
        return icon

    def __init__(self, shape, *args, **kwargs):

        super(ShapeItem, self).__init__(str(shape), *args, **kwargs)
        self.mesh_icon = sw.SmartIcon('mesh')
        self.ghost_shape_icon = sw.SmartIcon('ghost_shape')
        self.intermediate_shape_icon = sw.SmartIcon('intermediate_shape')

        self.mesh_icon_y = sw.SmartIcon('mesh', color='yellow')
        self.ghost_shape_icon_y = sw.SmartIcon('ghost_shape', color='yellow')
        self.intermediate_shape_icon_y = sw.SmartIcon(
            'intermediate_shape', color='yellow')

        # self.yellow_icon = sw.SmartIcon('ref_position')
        self.shape = shape
        self.intermediate = False
        self.ghost = False
        self.shader = None
        self.assigned_shaders = []
        self.setIcon(self.icon)

    def set_shader(self, shader):
        self.shader = shader
        self.setIcon(self.icon)


class ShaderItem(QListWidgetItem):
    """QListWidgetITem that represents a Maya Shader node"""

    @property
    def icon(self):
        icon = self.shader_icon
        for _ in self.shaded_shapes:
            if _ is self.shape:
                icon = self.shader_icon_y
                # icon.set_color(QtGui.QColor(QtCore.Qt.yellow))
                # icon = self.yellow_icon
        return icon

    def __init__(self, shader, *args, **kwargs):

        super(ShaderItem, self).__init__(str(shader), *args, **kwargs)
        self.shader_icon = sw.SmartIcon('shader')
        self.shader_icon_y = sw.SmartIcon('shader', color='yellow')
        self.assigned_shader_icon = sw.SmartIcon('assigned_shader')
        # self.yellow_icon = sw.SmartIcon('ref_position')
        self.shader = shader
        self.shaded_shapes = []
        self.shape = None

        self.setIcon(self.icon)

    def set_shape(self, shape):
        self.shape = shape
        # self.setIcon(self.yellow_icon)
        self.setIcon(self.icon)


class ShadersDialog(MayaDockableDialog):
    ui_name = 'Shaders_Dialog'

    def __init__(self, parent=None):
        super(ShadersDialog, self).__init__(parent=parent)

        self.shader_items = []
        self.shape_items = []
        self.shaders = []

        self.shader_icon = sw.SmartIcon('shader')
        self.warning_icon = sw.SmartIcon('warning')

        self.setWindowIcon(self.shader_icon)
        self.setLayout(QVBoxLayout())

        self.shaded_geometry_holder = holders.SmartHolder(
            label=None,
            button_left=False,
            icon='mesh',
            item_type='mesh',
            multi=False,
            callback=self._updates_lists,
        )

        list_layout = QGridLayout()

        self.shapes_list_wid = QListWidget()
        self.shapes_list_wid.currentItemChanged.connect(
            self._selected_shape_changed)

        self.shaders_list_wid = QListWidget()
        self.shaders_list_wid.currentItemChanged.connect(
            self._selected_shader_changed)

        for i, label in enumerate(['Shapes', 'Shaders']):
            label_wid = QLabel(label)
            label_wid.setAlignment(QtCore.Qt.AlignCenter)
            list_layout.addWidget(label_wid, 0, i)
        list_layout.addWidget(self.shapes_list_wid, 1, 0)
        list_layout.addWidget(self.shaders_list_wid, 1, 1)

        diagnosis_layout = QGridLayout()
        diagnosis_icon_layout = QVBoxLayout()
        self.diagnosis_icon = sw.IconWidget()
        diagnosis_icon_layout.addWidget(self.diagnosis_icon)
        diagnosis_icon_layout.addStretch()
        self.diagnosis_label = QLabel()
        self.diagnosis_label.setWordWrap(True)
        diagnosis_layout.addLayout(diagnosis_icon_layout, 0, 0)
        diagnosis_layout.addWidget(self.diagnosis_label, 0, 1)
        diagnosis_layout.setColumnStretch(1, 1)

        self.layout().addWidget(QLabel('Shaded Geometry'))
        self.layout().addWidget(self.shaded_geometry_holder)
        self.layout().addLayout(list_layout)
        self.layout().addLayout(diagnosis_layout)
        buttons_layout = QHBoxLayout()
        for callback in (self._delete_ghost_shape,
                         self._assign_shader,
                         self._unassign_shader,
                         self._restore_shaders):
            buttons_layout.addWidget(sw.SmartButton(
                callback, icon=sw.SmartIcon(callback.__name__[1:])))
        self.layout().addLayout(buttons_layout)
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
        self.shapes_list_wid.clear()
        self.shaders_list_wid.clear()
        self.shader_items = []
        self.shape_items = []
        self.shaders = []
        self.shaded_shapes = []
        face_assignation = False
        if self.selection_shapes:
            for shape in self.selection_shapes:
                shape_item = ShapeItem(shape)
                shape_item.assigned_shaders = shaders.get_assigned_shaders(
                    shape)
                self.shapes_list_wid.addItem(shape_item)
                self.shape_items.append(shape_item)

                if shape_item.assigned_shaders:
                    if len(shape_item.assigned_shaders) > 1:
                        face_assignation = True
                    for assigned_shader in shape_item.assigned_shaders:
                        if assigned_shader not in self.shaders:
                            self.shaders.append(assigned_shader)
                            self.shaded_shapes.append([])
                            self.shaded_shapes[-1].append(shape)

        if self.shaders:
            for shader, shaded_shapes in zip(self.shaders, self.shaded_shapes):
                shader_item = ShaderItem(shader)
                shader_item.shaded_shapes = shaded_shapes
                self.shaders_list_wid.addItem(shader_item)
                self.shader_items.append(shader_item)
            message = ''
            if len(self.shaders) > 1:
                message += (
                    'More than one shader has been found on various shapes of '
                    'the same item.\nPlease make sure that only the correct '
                    'shader is assigned'.format(self.selected_shaded_geometry))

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

    def _selected_shape_changed(self, shape_item):
        self.shaders_list_wid.clearSelection()
        self._set_shader(None)
        self._set_shape(shape_item)

    def _set_shape(self, shape_item):
        for shader_item in self.shader_items:
            if shape_item:
                shader_item.set_shape(shape_item.shape)
            else:
                shader_item.set_shape(None)

    def _selected_shader_changed(self, shader_item):
        self.shapes_list_wid.clearSelection()
        self._set_shape(None)
        self._set_shader(shader_item)

    def _set_shader(self, shader_item):
        for shape_item in self.shape_items:
            if shader_item:
                shape_item.set_shader(shader_item.shader)
            else:
                shape_item.set_shader(None)

    @decorators.notify_user
    def _assign_shader(self):
        dialog = Dialog(shaders=self.shaders,
                        message='please select shader to assign')
        shader_index = dialog.exec_()
        shader_to_assign = None
        if shader_index < 0:
            # display.message('Aborted by user')
            raise RuntimeError('Aborted by user')
        try:
            shader_to_assign = str(self.shaders[shader_index])
            shaders.assignObjectListToShader(objList=[self.selected_shape],
                                             shader=self.shaders[shader_index])

        except ReferencedShadingError as e:
            dialog = smart_dialogs.ConfirmDialog(
                message=f'Selected geometry "{e.shape}" is assigned to a shader'
                        f', which does not longer exist, from a previous '
                        f'version of the reference "{e.reference}".\nThis '
                        f'reference needs to be unloaded in order to '
                        f'automatically remove the irrelevant referenceEdits.'
                        f'\nThis action is not undoable.\nDo you want to '
                        f'continue ?')
            if dialog.exec_():
                rig_shaders.remove_reference_shader_edits(e.reference, e.shape)

                shaders.assignObjectListToShader(
                    objList=[self.selected_shape],
                    shader=pymel_tools.cast_node(shader_to_assign))

    @decorators.notify_user
    def _unassign_shader(self):
        dialog = smart_dialogs.ConfirmDialog(message='Are you sure you want to '
                                                     'unassign shader from '
                                                     f'shape '
                                                     f'{self.selected_shape}?')
        if not dialog.exec_():
            raise RuntimeError('Aborted by user')
        shaders.unassign_shader(self.selected_shape)

    @decorators.notify_user
    def _delete_ghost_shape(self):
        """Delete selected shape (only if it's a real ghost shape)"""
        dialog = smart_dialogs.ConfirmDialog(message=f'Are you sure you want '
                                                     f'to delete shape '
                                                     f'{self.selected_shape} ?')
        if not dialog.exec_():
            raise RuntimeError('Aborted by user')

        if not self.shapes_list_wid.currentItem().intermediate:
            raise RuntimeError(
                'Selected shape {} is not an intermediate shape hence cannot '
                'be a ghost shape.'
                '\nDelete aborted.'.format(self.selected_shape))
        if not self.shapes_list_wid.currentItem().ghost:
            raise RuntimeError(
                'Selected shape {} is not identified as a ghost shape.'
                '\nDelete aborted.'.format(self.selected_shape))
        # else:
        #     raise RuntimeError(
        #         'Selected shape {} has connections and is not a ghost shape.'
        #         '\nDelete aborted.'
        #         .format(self.selected_shape))

    @decorators.notify_user
    def _restore_shaders(self):
        raise RuntimeError('Not implemented yet.')
