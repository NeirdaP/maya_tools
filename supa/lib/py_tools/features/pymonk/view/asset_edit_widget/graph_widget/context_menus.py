from qtpy import QtWidgets
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.logging import LOGGER
# import maya.cmds as cmds
import traceback


class ContextMenu(QtWidgets.QMenu):
    def __init__(self, *args, **kwargs):
        super(ContextMenu, self).__init__(*args, **kwargs)
        self._controller = None

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller


class AssetContextMenu(ContextMenu):
    def __init__(self, *args, **kwargs):
        super(AssetContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(AssetContextMenu, self).set_controller(controller)
        settings = (
            (self.controller.rename_asset, 'set_value'),
            (self.controller.select_and_apply_preset, 'add'),
            (self.controller.create_or_rebuild_asset_guides, 'add'),
            (self.controller.build_rig, 'rig'),
            (self.controller.unbuild_rig, 'remove'),
        )
        for callback, icon_name in settings:
            icon = sw.SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)


class LimbContextMenu(ContextMenu):
    def __init__(self, *args, **kwargs):
        super(LimbContextMenu, self).__init__(*args, **kwargs)

    def set_controller(self, controller):
        super(LimbContextMenu, self).set_controller(controller)
        hovered_pymel_limbs = self.controller.hovered_pymel_limbs
        LOGGER.info('hovered_pymel_limbs: {}'.format(hovered_pymel_limbs))
        self.controller.set_target_pymel_limbs(hovered_pymel_limbs)
        settings = (
            (self.controller.add_child_limb_on_hovered, 'add'),
            (self.controller.create_or_rebuild_guides_on_hovered, 'build_guides'),
            # (self._rebuild_limb_guide, 'rebuild_guides'),
            (self.controller.delete_guide, 'delete_guides'),
            (self.controller.build_limb, 'rig'),
            (self.controller.mirror_limb, 'rig'),
            (self.controller.unbuild_limb, 'remove'),
            (self.controller.rebuild_limb, 'remove'),
            (self.controller.delete_limbs, 'remove'),
        )
        for callback, icon_name in settings:
            icon = sw.SmartIcon(icon_name)
            self.addAction(icon, utils.get_nice_name(callback), callback)


class SelectContextMenu(ContextMenu):
    def __init__(self, items, title='Select', *args, **kwargs):
        super(SelectContextMenu, self).__init__(*args, **kwargs)
        self._items = items
        self.setWindowTitle(title)
        self.setMinimumWidth(150)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().setSpacing(0)
        # search bar to help looking for a specific limb through filter
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.textChanged.connect(self._update_list_widget)

        self.button_grp = QtWidgets.QButtonGroup(self)
        self.button_grp.buttonClicked.connect(self._validate_choice)
        self.add_items(self.items)

        for item in self.items:
            icon = sw.SmartIcon(item)
            self.addAction(icon, item, lambda a = item: a)

    @property
    def items(self):
        return self._items

    @property
    def buttons(self):
        return self._buttons_dict.values()

    def clear_items(self):
        for button in self.buttons:
            self.removeWidget(button)

    def add_item(self, item):
        button = QtWidgets.QPushButton(SmartIcon(item), item)
        # button = SmartButton(label=item)
        print('adding item {} ({})...'.format(item, type(item)))
        print('button: {}'.format(button))
        self.button_grp.addButton(button)

    def add_items(self, items):
        for item in items:
            self.add_item(item)
        for _ in self.button_grp.buttons():
            self.layout().addWidget(_)

    def _validate_choice(self, button):
        index = self.button_grp.buttons().index(button)
        print('index: {}'.format(index))
        self.done(index + 1)

    def _update_list_widget(self, search):
        self.items_layout.clear_items()
        filtered_items = []
        for item in self.items:
            if search in item:
                filtered_items.append(item)