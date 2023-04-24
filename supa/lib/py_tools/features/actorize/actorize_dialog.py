"""Actorize tool user interface."""
from qtpy import QtWidgets

from smks_core.shared_controllers.maya_scene_controller import \
    MayaSceneController
from supa.lib.py_tools.abstract_mvc_package.view import \
    AbstractMVCDialog
from smks_core.rigging.attributes import add_scale_attributes
from smks_core.rigging.actor import actorize
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import smart_widgets as sw


class SelectionError(Exception):
    """."""

    def __init__(self, message):
        """."""
        super(SelectionError, self).__init__(message)


class ActorizeDialog(AbstractMVCDialog):
    """Actorize Interface class."""
    ui_name = 'Actorize_Dialog'
    icon_name = 'actor'

    class Options:
        ADD_FLY = 'add_fly'
        ADD_MSH_GRP = 'add_msh_grp'
        ADD_RIG_ROOT_GRP = 'add_rig_root_grp'
        ADD_BKSN = 'add_bksn'
        ADD_VRAY_ATTR = 'add_vray_attr'
        ADD_ANIM_GRP = 'add_anim_grp'
        RAISE_ERROR = 'raise_error'

    def __init__(self, *args, **kwargs):
        super(ActorizeDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.maya_controller = MayaSceneController()
        # self.widget = ActorizeWidget()
        # self.layout().addWidget(self.widget)

        self._naming_convention = DEFAULT_NAMING_CONVENTION

        options_group_box = QtWidgets.QGroupBox('Options')
        options_group_box.setLayout(QtWidgets.QGridLayout())
        settings = (
            (self.Options.ADD_FLY, True),
            (self.Options.ADD_MSH_GRP, True),
            (self.Options.ADD_RIG_ROOT_GRP, True),
            (self.Options.ADD_BKSN, False),
            (self.Options.ADD_VRAY_ATTR, False),
            (self.Options.ADD_ANIM_GRP, True),
            (self.Options.RAISE_ERROR, True),
        )
        tooltips = {self.Options.ADD_FLY: 'Add a Fly controller as last '
                                          'controller.',
                    self.Options.ADD_MSH_GRP: 'Add a group named \'msh_grp\' '
                                              '(recommended).',
                    self.Options.ADD_RIG_ROOT_GRP: 'Add a rig_root_grp to be '
                                                   'the top level parent of '
                                                   'every other nodes ('
                                                   'recommended).',
                    self.Options.ADD_BKSN: 'Add a selection set named after '
                                           'the current asset (deprecated).',
                    self.Options.ADD_VRAY_ATTR: 'Add a user defined '
                                                '\'vrayUserAttr\' attribute on '
                                                'msh_grp for VRAK and VRay '
                                                'rendering (deprecated).',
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
            check_box = QtWidgets.QCheckBox(label)
            check_box.setChecked(state)
            check_box.setToolTip(tooltips.get(label))
            if label in (self.Options.ADD_VRAY_ATTR, ):
                check_box.setEnabled(state)
            options_group_box.layout().addWidget(check_box, row, col)
            self.check_boxes[label] = check_box
            row += 1

        # Buttons Layout ------------------------------------------------------
        buttons_layout = QtWidgets.QHBoxLayout()
        buttons_layout.addWidget(sw.SmartButton(self._actorize))
        buttons_layout.addWidget(sw.SmartButton(
            self._add_scale_attributes_on_selected))
        buttons_layout.addWidget(sw.SmartButton(self.reject, label='Cancel'))
        # ----------------------------------------------------------------------

        self.layout().addWidget(options_group_box)
        self.layout().addLayout(buttons_layout)

        self.setLayout(self.layout())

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
    def add_bksn(self):
        return self.check_boxes.get(self.Options.ADD_BKSN).isChecked()

    @property
    def add_vray_attr(self):
        return self.check_boxes.get(self.Options.ADD_VRAY_ATTR).isChecked()

    @property
    def add_anim_grp(self):
        return self.check_boxes.get(self.Options.ADD_ANIM_GRP).isChecked()

    @property
    def raise_error(self):
        return self.check_boxes.get(self.Options.RAISE_ERROR).isChecked()

    @property
    def naming_convention(self):
        return self._naming_convention

    @decorators.notify_user
    def _actorize(self):
        """Run actorize."""
        actorize(items=self.selected_transforms,
                 size=-1,
                 asset=None,
                 add_fly=self.add_fly,
                 add_msh_grp=self.add_msh_grp,
                 add_setup_root_grp=self.add_rig_root_grp,
                 add_bksn=self.add_bksn,
                 add_vray_attr=self.add_vray_attr,
                 add_anim_grp=self.add_anim_grp,
                 raise_error=self.raise_error,
                 naming_convention=self.naming_convention)

    def _add_scale_attributes_on_selected(self):
        for item in self.selected_transforms:
            try:
                add_scale_attributes(item, use_existing_attributes=True)
            except Exception as e:
                print(str(e))
