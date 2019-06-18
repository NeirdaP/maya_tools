import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt.templates import dockable_ui
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt.templates import dialogs
from supa.tools.lib.py_tools.maya import selection, hierarchy, skin, files
from . import mixamo_tools


reload(dockable_ui)
reload(mixamo_tools)
reload(dialogs)
reload(selection)
reload(hierarchy)
reload(skin)
reload(ressources_manager)
reload(files)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class MixamoToolsUiModel():
    def __init__(self):
        logger = logging.getLogger('MixamoToolsUiModel')
        logger.debug('__init__')
        self.mesh = ''
        self.root_joint = 'mixamorig:Hips'
        self.rest_frame = 0
        self.bind_pose_frame = -5
        self.connect_mode = 0
        self.start_dir = ''
        logger.debug('self: {}'.format(self))
        logger.debug('self.mesh: {}'.format(self.mesh))
        logger.debug('self.root_joint: {}'.format(self.root_joint))
        logger.debug('self.rest_frame: {}'.format(self.rest_frame))
        logger.debug('self.bind_pose_frame: {}'.format(self.bind_pose_frame))
        logger.debug('self.connect_mode: {}'.format(self.connect_mode))


class MixamoToolsUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'mixamo_tools_ui'

    def __init__(self, model, parent=None):
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        self.model = model

        super(MixamoToolsUi, self).__init__(parent=parent)

        # Get Icon
        mixamo_icon_path = ressources_manager.get_icon_path('mixamo_icon')
        mixamo_pixmap = QtGui.QPixmap(mixamo_icon_path)
        mixamo_icon = QtGui.QIcon(mixamo_pixmap)

        self.setWindowIcon(mixamo_icon)

        logger.debug(
            'self.model.connect_mode: {}'.format(self.model.connect_mode))

        main_layout = QtWidgets.QVBoxLayout()

        # Mixamo Group Box ####################################################
        mixamo_group_box = QtWidgets.QGroupBox('Mixamo')
        mixamo_layout = QtWidgets.QVBoxLayout()

        # Import Mixamo Scene Button ------------------------------------------

        import_mixamo_scene_button = QtWidgets.QPushButton(
            mixamo_icon, 'Import Mixamo Scene')
        import_mixamo_scene_button.clicked.connect(self.import_mixamo_scene)
        import_mixamo_scene_button.setToolTip(
            'Import an .FBX mixamo file containing a mixamo skeleton and a '
            'skinned mesh.')
        # ----------------------------------------------------------------------

        # Mixamo Elements -----------------------------------------------------
        mixamo_elements_group_box = QtWidgets.QGroupBox('Mixamo Elements')
        mixamo_elements_layout = QtWidgets.QVBoxLayout()
        lines = []
        settings = (
            (
                'Mesh', self._load_mesh,
                'Load any Skinned mesh from mixamo .FBX file to help guess its'
                ' original bind pose'),
            (
                'Root Joint', self._load_root_joint,
                "Load the first joint of mixamo skeleton's hierarchy, if "
                "different from default the root name 'mixamorig:Hips'."),
        )
        for label, callback, tooltip in settings:
            layout = QtWidgets.QHBoxLayout()
            label_item = QtWidgets.QLabel(label)
            label_item.setToolTip(tooltip)
            line = QtWidgets.QLineEdit()
            line.setReadOnly(True)
            line.setToolTip(tooltip)
            button = QtWidgets.QPushButton('<<')
            button.setToolTip(tooltip)
            button.setMaximumWidth(25)
            button.clicked.connect(callback)
            layout.addWidget(label_item)
            layout.addWidget(line)
            layout.addWidget(button)
            mixamo_elements_layout.addLayout(layout)

            lines.append(line)
        self.mesh_line, self.root_joint_line = lines
        # ----------------------------------------------------------------------

        # Bind Pose Settings --------------------------------------------------
        bind_pose_settings_group_box = QtWidgets.QGroupBox(
            'Bind Pose Settings')
        bind_pose_layout = QtWidgets.QVBoxLayout()
        bind_pose_settings_group_box.setLayout(bind_pose_layout)

        keyframe_layout = QtWidgets.QGridLayout()

        bind_pose_frame_label = QtWidgets.QLabel('bind_pose_frame')
        self.bind_pose_frame_line = QtWidgets.QLineEdit()
        self.bind_pose_frame_line.setValidator(QtGui.QIntValidator())
        self.bind_pose_frame_line.textChanged.connect(self._bind_pose_changed)

        rest_frame_label = QtWidgets.QLabel('rest_frame')
        self.rest_frame_line = QtWidgets.QLineEdit()
        self.rest_frame_line.setValidator(QtGui.QIntValidator())
        self.rest_frame_line.textChanged.connect(self._rest_frame_changed)

        keyframe_layout.addWidget(bind_pose_frame_label, 0, 0)
        keyframe_layout.addWidget(self.bind_pose_frame_line, 1, 0)
        keyframe_layout.addWidget(rest_frame_label, 0, 1)
        keyframe_layout.addWidget(self.rest_frame_line, 1, 1)

        bind_pose_icon_path = ressources_manager.get_icon_path('bind_pose')
        bind_pose_pixmap = QtGui.QPixmap(bind_pose_icon_path)
        bind_pose_icon = QtGui.QIcon(bind_pose_pixmap)

        set_bind_pose_button = QtWidgets.QPushButton(
            bind_pose_icon, "Set Mixamo Skeleton To Bind Pose")
        set_bind_pose_button.setToolTip(
            "Sets a full body animation 'rest key' on Mixamo skeleton at 'rest"
            " frame' to preserve existing animation and another 'bind_pose key"
            "' animation key at 'bind_pose_frame' to restore default skeleton "
            "position.")
        set_bind_pose_button.clicked.connect(self.set_bind_pose)
        bind_pose_layout.addLayout(keyframe_layout)
        # ----------------------------------------------------------------------

        mixamo_layout.addWidget(import_mixamo_scene_button)
        mixamo_layout.addWidget(mixamo_elements_group_box)
        mixamo_layout.addWidget(bind_pose_settings_group_box)
        mixamo_layout.addWidget(set_bind_pose_button)

        mixamo_group_box.setLayout(mixamo_layout)
        #######################################################################

        # Automonk Group Box ##################################################
        automonk_group_box = QtWidgets.QGroupBox('Automonk')
        automonk_layout = QtWidgets.QVBoxLayout()

        # Import Automonk Button ----------------------------------------------
        automonk_icon_path = ressources_manager.get_icon_path('supa_green_icon')
        automonk_pixmap = QtGui.QPixmap(automonk_icon_path)
        automonk_icon = QtGui.QIcon(automonk_pixmap)
        import_automonk_scene_button = QtWidgets.QPushButton(
            automonk_icon, 'Import Automonk Scene')
        import_automonk_scene_button.clicked.connect(
            self.import_automonk_scene)
        import_automonk_scene_button.setToolTip(
            'Import a .MayaASCII (.ma) file containing the automonk rig you '
            'want to connect.')
        # ---------------------------------------------------------------------

        # Connect Mode Layout -------------------------------------------------
        connect_mode_layout = QtWidgets.QHBoxLayout()
        connect_tooltip = (
            'Choose how the Mixamo skeleton will be connected to the automonk '
            'rig.')
        connect_mode_label = QtWidgets.QLabel('Connect Mode:')
        connect_mode_label.setToolTip(connect_tooltip)
        connect_mode_label.setMaximumWidth(80)

        self.connect_mode_combo_box = QtWidgets.QComboBox()
        self.connect_mode_combo_box.setToolTip(connect_tooltip)
        self.connect_mode_combo_box.setMaximumWidth(100)
        for mode in mixamo_tools.CONNECT_MODES:
            self.connect_mode_combo_box.addItem(mode)
        connect_mode_layout.addWidget(connect_mode_label)
        connect_mode_layout.addWidget(self.connect_mode_combo_box)
        connect_mode_layout.addStretch()
        # ---------------------------------------------------------------------

        # Connect Button ------------------------------------------------------
        connect_icon_path = ressources_manager.get_icon_path('connect_mixamo')
        connect_pixmap = QtGui.QPixmap(connect_icon_path)
        connect_icon = QtGui.QIcon(connect_pixmap)
        self.connect_button = QtWidgets.QPushButton(connect_icon, 'Connect')
        self.connect_button.setToolTip(
            "Makes the Automonk Rig a follower of the Mixamo Skeleton, using "
            "the specified 'Connect Mode' from above.")
        self.connect_button.clicked.connect(self.connect)
        # ---------------------------------------------------------------------

        # Covnert Button ------------------------------------------------------
        self.convert_button = QtWidgets.QPushButton('Convert (WIP)')
        self.convert_button.setToolTip(
            'Create a duplicate of Mixamo Skeleton that is compatible with the'
            ' automonk autorigging system')
        self.convert_button.clicked.connect(self.convert)
        self.convert_button.setToolTip(
            'Convert the mixamo skeleton into an automonk base skeleton (Not '
            'fully implemented yet).')
        self.convert_button.setDisabled(True)
        # ---------------------------------------------------------------------

        mixamo_elements_group_box.setLayout(mixamo_elements_layout)

        automonk_layout.addWidget(import_automonk_scene_button)
        automonk_layout.addLayout(connect_mode_layout)
        automonk_layout.addWidget(self.connect_button)
        automonk_layout.addWidget(self.convert_button)

        automonk_group_box.setLayout(automonk_layout)
        #######################################################################

        main_layout.addWidget(mixamo_group_box)
        main_layout.addWidget(automonk_group_box)
        main_layout.addStretch()
        self.setLayout(main_layout)
        self.root_joint_line.setMinimumWidth(100)
        self._initialize()
        self.connect_mode_combo_box.currentIndexChanged.connect(
            self._connect_mode_changed)

    def _initialize(self):
        logger = logging.getLogger('_initialize')
        logger.setLevel(logging.INFO)
        logger.debug('self.model {}'.format(self.model))
        logger.debug('self.model.mesh: {}'.format(self.model.mesh))
        logger.debug('self.model.root_joint: {}'.format(self.model.root_joint))
        logger.debug('self.model.rest_frame: {}'.format(self.model.rest_frame))
        logger.debug(
            'self.model.bind_pose_frame: {}'.format(
                self.model.bind_pose_frame))
        logger.debug(
            'self.model.connect_mode: {}'.format(self.model.connect_mode))

        self.mesh_line.setText(self.model.mesh)
        self.root_joint_line.setText(self.model.root_joint)
        self.rest_frame_line.setText(str(self.model.rest_frame))
        self.bind_pose_frame_line.setText(str(self.model.bind_pose_frame))
        self.connect_mode_combo_box.setCurrentIndex(self.model.connect_mode)

    def _load_mesh(self):
        selected_meshes = selection.get_selected_meshes()
        if selected_meshes:
            logger = logging.getLogger('set_bind_pose')
            logger.setLevel(logging.INFO)
            amount = len(selected_meshes)
            logger.debug('amount: {}'.format(amount))
            if amount > 1:
                warning_dialog = dialogs.ErrorDialog(
                    'Only one single mesh can be provided at a time.\nLast '
                    'selected mesh will be used as reference mesh by default.')
                warning_dialog.exec_()
            self.model.mesh = selected_meshes[-1]
            for mesh in selected_meshes:
                if not skin.get_relatedSkinClusters(mesh):
                    LOGGER.warning(
                        "mesh '{}' is not deformed by a skinCluster".format(
                            mesh))
                self.model.mesh = mesh
        else:
            LOGGER.error('Please select a skinned mesh first.')
            self.model.mesh = ''
        self.mesh_line.setText(self.model.mesh)

    def _load_root_joint(self):
        logger = logging.getLogger('_load_root_joint')
        logger.setLevel(logging.INFO)
        selected_joints = selection.get_selected_joints()
        if selected_joints:
            logger.debug('{} joints selected'.format(len(selected_joints)))
            amount = len(selected_joints)
            logger.debug('amount: {}'.format(amount))
            if amount > 1:
                warning_dialog = dialogs.WarningDialog(
                    'Only one single root_joint can be provided at a time.\n'
                    'Last selected mesh will be used as reference mesh by '
                    'default.')
                warning_dialog.exec_()
            self.model.root_joint = selected_joints[-1]

            message = 'Every selected joint seems to have a joint parent.'
            for joint in selected_joints:
                if not hierarchy.check_root_joint(joint):
                    self.model.root_joint = joint
                    message = None
            if message:
                logger.error(message)
                error_dialog = dialogs.ErrorDialog(message)
                error_dialog.exec_()
        else:
            LOGGER.error('Please select root_joint first.')
            self.model.root_joint = ''
        self.root_joint_line.setText(self.model.root_joint)

    def _bind_pose_changed(self, text):
        logger = logging.getLogger('_bind_pose_changed')
        logger.setLevel(logging.INFO)
        logger.debug('text: {}'.format(text))
        self.model.bind_pose_frame = int(text)
        LOGGER.debug(
            'self.model.bind_pose_frame: {}'.format(
                self.model.bind_pose_frame))

    def _rest_frame_changed(self, text):
        logger = logging.getLogger('_rest_frame_changed')
        logger.setLevel(logging.INFO)
        logger.debug('text: {}'.format(text))
        self.model.rest_frame = int(text)
        LOGGER.debug('self.model.rest_frame: {}'.format(self.model.rest_frame))

    def _connect_mode_changed(self, mode_index):
        logger = logging.getLogger('_connect_mode_changed')
        logger.setLevel(logging.INFO)
        logger.debug('mode_index: {}'.format(mode_index))
        self.model.connect_mode = mode_index
        LOGGER.debug(
            'self.model.connect_mode: {}'.format(self.model.connect_mode))

    def import_mixamo_scene(self):
        scene_path = files.get_scene_path(self.model.start_dir)
        logger = logging.getLogger('import_mixamo_scene')
        logger.setLevel(logging.DEBUG)
        logger.debug('scene_path: {}'.format(scene_path))
        if not scene_path:
            LOGGER.error('Wrong scene_path: {}'.format(scene_path))
            return False
        files.import_mixamo_file(scene_path)

    def import_automonk_scene(self):
        scene_path = files.get_scene_path(self.model.start_dir)
        logger = logging.getLogger('import_automonk_scene')
        logger.setLevel(logging.DEBUG)
        logger.debug('scene_path: {}'.format(scene_path))
        if not scene_path:
            LOGGER.error('Wrong scene_path: {}'.format(scene_path))
            return False
        files.import_automonk_file(scene_path)

    def set_bind_pose(self):
        logger = logging.getLogger('set_bind_pose')
        logger.setLevel(logging.INFO)
        logger.debug('self.model.mesh: {}'.format(self.model.mesh))
        if not self.model.mesh:
            error_dialog = dialogs.ErrorDialog(
                'Please Provide a Mesh which is bound to a mixamo skeleton '
                'first')
            error_dialog.exec_()
            return False
        if not self.model.root_joint:
            error_dialog = dialogs.ErrorDialog(
                'Please Provide a mixamo skeleton Root Joint'
                'first')
            error_dialog.exec_()
            return False

        if not mixamo_tools.set_bind_pose(
                self.model.mesh,
                root_joint=self.model.root_joint,
                rest_frame=self.model.rest_frame,
                bind_pose_frame=self.model.bind_pose_frame):
            return False
        return True

    def connect(self):
        logger = logging.getLogger('connect')
        logger.setLevel(logging.INFO)
        logger.info(
            'self.model.connect_mode: {}'.format(self.model.connect_mode))
        message = mixamo_tools.connect_mixamo(mode=self.model.connect_mode)
        if message:
            logger.error(message)
            error_dialog = dialogs.ErrorDialog(message)
            error_dialog.exec_()

    def convert(self):
        logger = logging.getLogger('convert')
        logger.setLevel(logging.INFO)
        logger.debug('self.model.root_joint: {}'.format(self.model.root_joint))
        mixamo_tools.convert_skeleton(root_joint=self.model.root_joint)
