import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.qt import dockable_ui
from supa.tools.lib.py_tools.maya import blendshapes, selection, deformers
from supa.tools.lib.py_tools.rigging import extract_blendshapes
from supa.tools.lib.py_tools.rigging import blendshape_tools
from supa.tools.lib.py_tools.qt import smart_widgets as sw

# reload(dialogs)
# reload(blendshapes)
# reload(selection)
# reload(deformers)
# reload(extract_blendshapes)
# reload(blendshape_tools)
# reload(sw)

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class BlendShapesUiModel():
    def __init__(self):
        print('BlendShapesUiModel')
        self.selected_items = []
        self.selected_item = ''
        self.bs_nodes = []

        self.remote_bs_node = ''
        self.remote_bs_grp = ''
        self.base_item = ''
        self.remote_item = ''
        self.remote_factor = 0.1
        self.extract_weight_values = [1]
        self.keep_current_weights = 0


class BlendShapesUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'blendshapes_ui'

    def __init__(self, model_instance, parent=None):
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        self.model = model_instance

        super(BlendShapesUi, self).__init__(parent=parent)

        self.resize(350, 10)
        # Main Layout ---------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        # Source item Layout --------------------------------------------------
        source_item_layout = QtWidgets.QHBoxLayout()

        source_item_btn = QtWidgets.QPushButton('Load Source Item')
        source_item_btn.clicked.connect(self._source_item_btn_pushed)
        source_item_layout.addWidget(source_item_btn)

        self._source_item_line = QtWidgets.QLineEdit(self.model.selected_item)
        self._source_item_line.setReadOnly(True)
        self._source_item_line.textChanged.connect(
            self._source_item_line_text_changed)
        source_item_layout.addWidget(self._source_item_line)
        # ----------------------------------------------------------------------

        # BsNodes Layout ------------------------------------------------------
        bs_nodes_layout = QtWidgets.QHBoxLayout()

        source_blendshape_label = QtWidgets.QLabel('Associated bsNodes')
        bs_nodes_layout.addWidget(source_blendshape_label)

        self._bs_nodes_amount_line = QtWidgets.QLineEdit()
        self._bs_nodes_amount_line.setMaximumWidth(50)
        self._bs_nodes_amount_line.setReadOnly(True)
        bs_nodes_layout.addWidget(self._bs_nodes_amount_line)

        self._bs_nodes_line = QtWidgets.QLineEdit()
        self._bs_nodes_line.setReadOnly(True)
        bs_nodes_layout.addWidget(self._bs_nodes_line)
        # ----------------------------------------------------------------------

        # Select Button ------------------------------------------------------
        select_bs_node_btn = QtWidgets.QPushButton('Select blendShape Node')
        select_bs_node_btn.clicked.connect(
            self._select_bs_node_btn_pushed)
        # ----------------------------------------------------------------------

        current_weights_tooltip = ('''
            Check this if you want to keep the current weights settings, or
            uncheck if you want every shape to be reset to 0 before extraction.
        ''')
        extract_settings_layout = QtWidgets.QHBoxLayout()

        keep_current_weights_layout = QtWidgets.QHBoxLayout()
        self.keep_current_weights_check_box = QtWidgets.QCheckBox()
        self.keep_current_weights_check_box.stateChanged.connect(
            self._update_keep_current_weights)
        self.keep_current_weights_check_box.setToolTip(current_weights_tooltip)
        self.keep_current_weights_check_box.setChecked(
            self.model.keep_current_weights)

        extract_weight_values_label = QtWidgets.QLabel('Extract Weight Values')
        extract_weight_values_label.setToolTip(
            self._update_extract_weight_values.__doc__)

        extract_weight_values_str = [
            str(v) for v in self.model.extract_weight_values]
        extract_weight_values = ','.join(extract_weight_values_str)
        self.extract_weight_values_line = QtWidgets.QLineEdit(
            extract_weight_values)
        self.extract_weight_values_line.textChanged.connect(
            self._update_extract_weight_values)
        self.extract_weight_values_line.setToolTip(
            self._update_extract_weight_values.__doc__)

        validator = QtGui.QDoubleValidator()
        self.extract_weight_values_line.setValidator(validator)

        keep_current_weights_label = QtWidgets.QLabel('Keep Current Weights')
        keep_current_weights_label.setToolTip(current_weights_tooltip)

        keep_current_weights_layout.addWidget(
            self.keep_current_weights_check_box)
        keep_current_weights_layout.addWidget(keep_current_weights_label)
        keep_current_weights_layout.addStretch()

        extract_settings_layout.addWidget(extract_weight_values_label)
        extract_settings_layout.addWidget(self.extract_weight_values_line)
        extract_settings_layout.addLayout(keep_current_weights_layout)

        # BsNodes Layout ------------------------------------------------------
        extract_blendshapes_btn = QtWidgets.QPushButton(
            'Extract blendShapes from bsNode')
        extract_blendshapes_btn.clicked.connect(
            self._extract_blendshapes_btn_pushed)
        # ----------------------------------------------------------------------

        # bs group ------------------------------------------------------------
        remote_bs_layout = QtWidgets.QHBoxLayout()

        bs_grp_btn = QtWidgets.QPushButton('Load Bs Grp')
        bs_grp_btn.clicked.connect(self._bs_grp_btn_pushed)
        remote_bs_layout.addWidget(bs_grp_btn)

        self._remote_bs_grp_line = QtWidgets.QLineEdit()
        self._remote_bs_grp_line.setReadOnly(True)
        remote_bs_layout.addWidget(self._remote_bs_grp_line)
        # ----------------------------------------------------------------------

        # bs_layout -----------------------------------------------------------
        base_item_layout = QtWidgets.QHBoxLayout()

        base_item_btn = QtWidgets.QPushButton('Load Base Item')
        base_item_btn.clicked.connect(self._base_item_btn_pushed)
        base_item_layout.addWidget(base_item_btn)

        self._base_item_line = QtWidgets.QLineEdit()
        self._base_item_line.setReadOnly(True)
        base_item_layout.addWidget(self._base_item_line)
        # ----------------------------------------------------------------------

        # remote_item ---------------------------------------------------------
        remote_item_layout = QtWidgets.QHBoxLayout()

        remote_item_btn = QtWidgets.QPushButton('Load Remote Item')
        remote_item_btn.clicked.connect(self._remote_item_btn_pushed)
        remote_item_layout.addWidget(remote_item_btn)

        self._remote_item_line = QtWidgets.QLineEdit()
        self._remote_item_line.setReadOnly(True)
        remote_item_layout.addWidget(self._remote_item_line)
        # ----------------------------------------------------------------------

        # remote_btn -------------------------------------------------------
        remote_blendshapes_btn = QtWidgets.QPushButton(
            'Add Remote blendShapes from bs node')
        remote_blendshapes_btn.clicked.connect(
            self._remote_blendshapes_btn_pushed)
        # ----------------------------------------------------------------------

        # copy node button
        copy_bsnode_btn = sw.SmartButton(self.copy_blendshape_node)

        add_input_blendshapes_btn = sw.SmartButton(self._add_input_blendshapes)

        layout.addLayout(source_item_layout)
        layout.addLayout(bs_nodes_layout)
        layout.addWidget(select_bs_node_btn)
        layout.addLayout(extract_settings_layout)
        layout.addWidget(extract_blendshapes_btn)
        layout.addLayout(remote_bs_layout)
        layout.addLayout(base_item_layout)
        layout.addLayout(remote_item_layout)
        layout.addWidget(remote_blendshapes_btn)
        layout.addWidget(copy_bsnode_btn)
        layout.addWidget(add_input_blendshapes_btn)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self._update_source_item_line()
        self._update_bs_nodes_amount_line()
        self._update_bs_nodes_line()
        self._update_remote_bs_grp_line()
        self._update_base_item_line()
        self._update_remote_item_line()

    # Private methods
    # update QLineEdit callbacks ----------------------------------------------
    def _update_source_item_line(self):
        self._source_item_line.setText(self.model.selected_item)

    def _update_bs_nodes_amount_line(self):
        self._bs_nodes_amount_line.setText(str(len(self.model.bs_nodes)))

    def _update_bs_nodes_line(self):
        if self.model.bs_nodes:
            self._bs_nodes_line.setText(self.model.bs_nodes[0])

    def _update_remote_bs_grp_line(self):
        self._remote_bs_grp_line.setText(self.model.remote_bs_grp)

    def _update_base_item_line(self):
        self._base_item_line.setText(self.model.base_item)

    def _update_remote_item_line(self):
        self._remote_item_line.setText(self.model.remote_item)

    # Button Pushed callbacks -------------------------------------------------
    def _source_item_btn_pushed(self):
        selected_items = selection.get_selected_items()
        if selected_items:
            self.model.selected_items = selected_items
            self.model.selected_item = selected_items[0]
            print(
                'self.model.selected_item: {}'
                .format(self.model.selected_item))
            print self.model.selected_item
            self._update_source_item_line()

    def _bs_grp_btn_pushed(self):
        selected_items = selection.get_selected_items()
        if selected_items:
            self.model.remote_bs_grp = selected_items[0]
            print(
                'self.model.remote_bs_grp: {}'
                .format(self.model.remote_bs_grp))
            print self.model.remote_bs_grp
            self._update_remote_bs_grp_line()

    def _base_item_btn_pushed(self):
        selected_items = selection.get_selected_items()
        if selected_items:
            self.model.base_item = selected_items[0]
            print(
                'self.model.base_item: {}'
                .format(self.model.base_item))
            print self.model.base_item
            self._update_base_item_line()

    def _remote_item_btn_pushed(self):
        selected_items = selection.get_selected_items()
        if selected_items:
            self.model.remote_item = selected_items[0]
            print(
                'self.model.remote_item: {}'
                .format(self.model.remote_item))
            print self.model.remote_item
            self._update_remote_item_line()

    def _select_bs_node_btn_pushed(self):
        selection.select_items(self.model.bs_nodes)

    def _extract_blendshapes_btn_pushed(self):
        if not self.model.bs_nodes:
            LOGGER.error(
                'Please Load an item deformed by a blendShape node first!')
        for bs_node in self.model.bs_nodes:
            bs_names = extract_blendshapes.extract_blendshapes_from_item(
                self.model.selected_item,
                values=self.model.extract_weight_values,
                keep_current_weights=self.model.keep_current_weights)
            LOGGER.info('Extracted {} blendshapes'.format(len(bs_names)))

    def _remote_blendshapes_btn_pushed(self):
        blendshape_tools.remote_blendshapes(
            bs_node=self.model.remote_bs_node,
            bs_grp=self.model.remote_bs_grp,
            base_item=self.model.base_item,
            remote_item=self.model.remote_item,
            remote_factor=self.model.remote_factor)

    def _update_keep_current_weights(self, state):
        self.model.keep_current_weights = state

    def _update_extract_weight_values(self, text):
        """
        Update Extract Weight Values.

        Specify values (separated by ,) to extract the blendshape at.
        Default is set to 1 only.
        """
        logger = logging.getLogger('_update_extract_weight_values')
        logger.setLevel(logging.DEBUG)
        self.model.extract_weight_values = [int(v) for v in text.split(',')]
        logger.debug(
            'self.model.extract_weight_values: {}'.format(
                self.model.extract_weight_values))

    # QLineEdit text changed callbacks ----------------------------------------
    def _source_item_line_text_changed(self):
        self.model.bs_nodes = blendshapes.get_blendshapes_nodes_from_item(
            self.model.selected_item)
        print 'bs_nodes: {}'.format(len(self.model.bs_nodes))

        if self.model.bs_nodes:
            self._update_bs_nodes_amount_line()
            self._update_bs_nodes_line()

    @staticmethod
    def copy_blendshape_node():
        """Copy Blendshape Node."""
        logger = logging.getLogger('copy_blendshape_node')
        logger.setLevel(logging.DEBUG)
        selected_items = selection.get_selected_meshes()
        if not selected_items:
            message = (
                "Error: No meshes Selected. You must select first the "
                "source geometry, and then the destination geometry.")
            logger.error(message)
            error_dialog = dialogs.ErrorDialog(message)
            error_dialog.exec_()
            return

        if len(selected_items) < 2:
            message = (
                "Less than 2 items selected. You must select first the "
                "source geometry, and then the destination geometry.")
            logger.error(message)
            error_dialog = dialogs.ErrorDialog(message)
            error_dialog.exec_()
            return

        source_item = selected_items[0]
        logger.debug('source_item: {}'.format(source_item))
        destination_item = selected_items[1]
        logger.debug('destination_item: {}'.format(destination_item))

        source_bsnodes = deformers.get_related_deformer(
            item=source_item, deformer_type='blendshape')
        if not source_bsnodes:
            message = (
                "No blendshape node found from source item: '{}'.".format(
                    source_item))
            logger.error(message)
            error_dialog = dialogs.ErrorDialog(message)
            error_dialog.exec_()
            return

        confirm_dialog = dialogs.ConfirmDialog(
            "You are about to replicate {} blendshape nodes from item: {}"
            "\n{}\nOnto item: {}"
            .format(
                len(source_bsnodes),
                source_item,
                source_bsnodes,
                destination_item))
        if not confirm_dialog.exec_():
            logger.warning('Aborted by User')
            return False

        related_blendShape_nodes = blendshape_tools.copy_blendshape_node(
            source_bsnodes=source_bsnodes, destination_item=destination_item)
        for related_blendShape_node in related_blendShape_nodes:
            print related_blendShape_node

    def _add_input_blendshapes(self):
        selected_deformables = []
        selected_deformables = selection.get_selected_deformables()
        logging.info('{} deformable items are selected'.format(len(
            selected_deformables)))
        if not selected_deformables:
            logging.error('Please select at least one deformable item first.')
            return False
        blendshape_tools.add_smart_input_blendshapes(selected_deformables)
        return True
