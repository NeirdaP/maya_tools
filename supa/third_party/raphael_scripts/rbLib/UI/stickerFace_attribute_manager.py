
import pymel.core as pm

from PySide2.QtWidgets import QVBoxLayout
from PySide2.QtWidgets import QHBoxLayout

from . import button
from . import window
from . import list_widget
from .. utils import file
from .. utils import mesh as utils_mesh
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog


SMKS_ATTR = 'smks_asset_name'


class Model(object):

    """Model"""

    def __init__(self):
        super(Model, self).__init__()


class View(MayaDockableDialog):

    """View"""
    ui_name = 'stickerFace_attribute_manager'

    def __init__(self, controller, *args, **kwargs):
        super(View, self).__init__(*args, **kwargs)

        self.controller = controller
        self.window = window.Window(
            icon_type='cartoon_cogwheel',
            title='Sticker Face Attribute Manager',
            parented_to_maya=False,
            parent=self)

        # layouts
        box_layout = QVBoxLayout()
        button_layout = QHBoxLayout()

        # widgets
        self.obj_list = list_widget.ListWidget()

        # buttons
        minus_button = button.Button(
            icon_type='minus', background_rgb=(20, 10, 60),
            border_style='outset', border_width='2px',
            callback=self._minus_callback)

        plus_button = button.Button(
            icon_type='plus', callback=self._plus_callback)

        refresh_button = button.Button(
            icon_type='refresh', callback=self._refresh_callback)

        # parent
        self.window.setLayout(box_layout)
        box_layout.addWidget(refresh_button)
        box_layout.addWidget(self.obj_list)
        box_layout.addLayout(button_layout)
        button_layout.addWidget(minus_button)
        button_layout.addWidget(plus_button)

    def add_item(self, item):

        self.obj_list.addItem(item)

    def _minus_callback(self):

        '''
        Remove stickerFace attribute from selected item in list
        '''

        selected = self.obj_list.selectedItems()
        for item in selected:
            index = self.obj_list.row(item)
            self.obj_list.takeItem(index)
            self.controller.remove_attr(item.text())

    def _plus_callback(self):

        '''
        Add stickerFace attribute to deformed shape of selected mesh
        '''

        self.controller.add_attr_to_selected()

    def _refresh_callback(self):

        '''
        Refresh list
        '''

        self.obj_list.clear()
        self.controller.update_interface()


class Controller(object):

    """Controler"""

    def __init__(self):
        super(Controller, self).__init__()

        self.view = View(self)
        self.model = Model()
        self.update_interface()

    def get_stickerFace_meshes(self):

        mesh_list = pm.ls(type='mesh')
        stickerFace_mesh_list = []

        for mesh in mesh_list:
            if pm.attributeQuery(SMKS_ATTR, node=mesh, ex=True):

                stickerFace_mesh_list.append(mesh.name())

        return stickerFace_mesh_list

    def remove_attr(self, obj):

        obj = pm.PyNode(obj)
        pm.setAttr('%s.%s' % (obj, SMKS_ATTR), e=1, l=0)
        pm.deleteAttr(obj, at=SMKS_ATTR)

    def add_attr_to_selected(self):

        sel = pm.ls(sl=1, typ='transform')

        scene_name = file.get_scene_name()

        for obj in sel:

            shape = utils_mesh.get_deformed_shape(obj)

            if not pm.attributeQuery(SMKS_ATTR, node=shape, ex=True):

                pm.addAttr(shape, ln=SMKS_ATTR, dt='string')
                pm.setAttr('%s.%s' % (shape, SMKS_ATTR), scene_name)
                self.view.add_item(shape.name())

    def update_interface(self):

        meshes = self.get_stickerFace_meshes()

        for mesh in meshes:

            self.view.add_item(mesh)
