"""Actorize tool user interface."""
from qtpy.QtWidgets import (QGroupBox, QVBoxLayout, QCheckBox, QGridLayout,
                  QHBoxLayout)

from smks_core.rigging.attributes import add_scale_attributes
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.smart_widgets import (SmartButton, SmartIcon,
                                                ExpandingButton)


class OptionGroupBox(QGroupBox):
    class Options:
        ADD_FLY = 'add_fly'
        ADD_MSH_GRP = 'add_msh_grp'
        ADD_RIG_ROOT_GRP = 'add_rig_root_grp'
        ADD_BAKE_OUTPUT_SET = 'add_bake_output_set'
        ADD_VRAY_ATTR = 'add_vray_attr'
        ADD_ANIM_GRP = 'add_anim_grp'
        RAISE_ERROR = 'raise_error'

    def __init__(self, *args, **kwargs):
        super().__init__('Options', *args, **kwargs)
        self.setLayout(QGridLayout())
        settings = (
            (self.Options.ADD_FLY, True),
            (self.Options.ADD_MSH_GRP, True),
            (self.Options.ADD_RIG_ROOT_GRP, True),
            (self.Options.ADD_BAKE_OUTPUT_SET, False),
            (self.Options.ADD_ANIM_GRP, True),
            (self.Options.RAISE_ERROR, True),
        )
        tooltips = {
            self.Options.ADD_FLY: 'Add a Fly controller as last '
                                  'controller.',
            self.Options.ADD_MSH_GRP: 'Add a group named \'msh_grp\' '
                                      '(recommended).',
            self.Options.ADD_RIG_ROOT_GRP: 'Add a rig_root_grp to be '
                                           'the top level parent of '
                                           'every other nodes ('
                                           'recommended).',
            self.Options.ADD_BAKE_OUTPUT_SET: 'Add a selection set '
                                              'named after the current '
                                              'asset.',
            self.Options.ADD_ANIM_GRP: 'Add a group named \'anim_grp\' '
                                       'to be the direct parent of the '
                                       'higher controller in the '
                                       'hierarchy',
            self.Options.RAISE_ERROR: 'Tick if you want to be '
                                      'informed of any error '
                                      'happening during actorize.'}
        self.check_boxes = {}
        row = 0
        col = 0
        for i, (label, state) in enumerate(settings):
            if not col and i > len(settings) * .5:
                col = 1
                row = 0
            check_box = QCheckBox(label)
            check_box.setChecked(state)
            check_box.setToolTip(tooltips.get(label))
            if label in (self.Options.ADD_VRAY_ATTR,):
                check_box.setEnabled(state)
            self.layout().addWidget(check_box, row, col)
            check_box.setEnabled(False)
            self.check_boxes[label] = check_box
            row += 1
    

class ActorizeDialog(MayaDockableDialog):
    """Actorize Interface class."""
    ui_name = 'Actorize_Dialog'
    icon_name = 'actor'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QGridLayout())
        self._controller = None

        # Buttons Layout ------------------------------------------------------
        buttons_layout = QHBoxLayout()

        self.actorize_button = ExpandingButton(icon=SmartIcon('actor'),
                                               label=None)
        self.create_guides_button = SmartButton(icon=SmartIcon('guides'),
                                                label=None)
        self.build_rig_button = SmartButton(icon=SmartIcon('rig'), label=None)
        self.unactorize_button = SmartButton(icon=SmartIcon('delete'),
                                             label=None)
        self.add_scale_attributes_on_selected_button = SmartButton(label=None)
        self.cancel_button = SmartButton(label='Cancel')
        sequential_buttons_layout = QVBoxLayout()
        for button in (self.create_guides_button, self.build_rig_button,
                       self.unactorize_button):
            sequential_buttons_layout.addWidget(button)
        # ----------------------------------------------------------------------

        # self.layout().addWidget(OptionGroupBox())
        self.layout().addWidget(self.actorize_button, 0, 1)
        self.layout().addLayout(sequential_buttons_layout, 0, 0)
        # self.layout().addLayout(self.add_scale_attributes_on_selected_button)

        self.setLayout(self.layout())

    @property
    def controller(self):
        return self._controller

    @property
    def selected_transforms(self):
        return self.maya_controller.selected_transforms

    @property
    def add_fly(self):
        return self.check_boxes.get(self.Options.ADD_FLY).isChecked()

    @property
    def add_msh_grp(self):
        return self.check_boxes.get(self.Options.ADD_MSH_GRP).isChecked()

    @property
    def add_rig_root_grp(self):
        return self.check_boxes.get(self.Options.ADD_RIG_ROOT_GRP).isChecked()

    @property
    def add_bake_output_set(self):
        return self.check_boxes.get(self.Options.ADD_BAKE_OUTPUT_SET).isChecked()

    @property
    def add_anim_grp(self):
        return self.check_boxes.get(self.Options.ADD_ANIM_GRP).isChecked()

    @property
    def raise_error(self):
        return self.check_boxes.get(self.Options.RAISE_ERROR).isChecked()

    def _delete_actor(self):
        self.controller.asset.delete()

    def _add_scale_attributes_on_selected(self):
        for item in self.selected_transforms:
            try:
                add_scale_attributes(item, use_existing_attributes=True)
            except Exception as e:
                print(str(e))

    def set_controller(self, controller):
        self._controller = controller

        self.actorize_button.subscribe(self.controller.actorize)

        self.create_guides_button.subscribe(
            self.controller.create_asset_and_build_guides)
        self.build_rig_button.subscribe(self.controller.build_asset_rig)

        self.unactorize_button.subscribe(self.controller.unactorize)
        self.add_scale_attributes_on_selected_button.subscribe(
            self._add_scale_attributes_on_selected)
        self.cancel_button.subscribe(self.reject)
