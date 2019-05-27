import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection, name as maya_name
from supa.tools.lib.ui.tools import ui_tools
from supa.tools.lib.ui.blocs import axis_combo_box
from supa.tools.lib.py_tools.rigging import skin_proxy, script_curve
from supa.tools.lib.py_tools.rigging import shapes_lib_manager
from supa.tools.lib.py_tools.maya import joints

reload(selection)
reload(maya_name)
reload(ui_tools)
reload(axis_combo_box)
reload(skin_proxy)
reload(script_curve)
reload(shapes_lib_manager)
reload(joints)


class SkinProxyNameInputDialog(QtWidgets.QInputDialog):
    def __init__(self, pre_filled_text=''):
        super(SkinProxyNameInputDialog, self).__init__()

        self.setLabelText('Please enter rivet name')
        if pre_filled_text:
            self.setTextValue(pre_filled_text)


class SkinProxyUi(QtWidgets.QGroupBox):
    def __init__(self, title='Skin Proxy', model=None, parent=None):

        super(SkinProxyUi, self).__init__(title, parent=parent)

        self.model = model

        # Skin Proxy ----------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        inter_layout = QtWidgets.QHBoxLayout()

        validator = QtGui.QDoubleValidator()

        # Pre inter checkBox
        pre_layout = QtWidgets.QHBoxLayout()

        pre_label = QtWidgets.QLabel('Pre-Inter')

        pre_line = QtWidgets.QLineEdit()
        pre_line.setText(str(self.model.pre_inter))
        pre_line.textChanged.connect(self._update_pre_inter)
        pre_line.setValidator(validator)

        pre_layout.addWidget(pre_line)
        pre_layout.addWidget(pre_label)
        pre_layout.addStretch()

        # Post inter checkBox
        post_layout = QtWidgets.QHBoxLayout()

        post_label = QtWidgets.QLabel('Post-Inter')

        post_line = QtWidgets.QLineEdit()
        post_line.setText(str(self.model.post_inter))
        post_line.textChanged.connect(self._update_post_inter)
        post_line.setValidator(validator)

        post_layout.addWidget(post_line)
        post_layout.addWidget(post_label)
        post_layout.addStretch()

        inter_layout.addLayout(pre_layout)
        inter_layout.addLayout(post_layout)

        # Create Skin Proxy Button
        create_skin_proxy_button = QtWidgets.QPushButton('Create Skin Proxy')
        icon_path = ui_tools.get_generic_icon('skin_proxy_icon')
        icon = QtGui.QIcon(QtGui.QPixmap(icon_path))
        create_skin_proxy_button.setIcon(icon)
        create_skin_proxy_button.clicked.connect(
            self.create_skin_proxy_button_pushed)

        self.axis_combo_box = axis_combo_box.OptionnalAxisComboBox()

        layout.addLayout(inter_layout)
        layout.addWidget(self.axis_combo_box)
        layout.addWidget(create_skin_proxy_button)

        self.setLayout(layout)

    def _update_pre_inter(self, text):
        logger = logging.getLogger('_update_pre_inter')
        logger.setLevel(logging.DEBUG)
        self.model.pre_inter = float(text)
        logger.debug('self.model.pre_inter: {}'.format(self.model.pre_inter))

    def _update_post_inter(self, text):
        logger = logging.getLogger('_update_post_inter')
        logger.setLevel(logging.DEBUG)
        self.model.post_inter = float(text)
        logger.debug('self.model.post_inter: {}'.format(self.model.post_inter))

    def create_skin_proxy_button_pushed(self):
        '''
        Create a skin proxy from the selected joints
        '''
        logger = logging.getLogger('create_skin_proxy')
        logger.setLevel(logging.DEBUG)

        selected_items = selection.get_selected_items()
        logger.debug(
            '{} item(s) selected: {}'.format(
                len(selected_items), selected_items))
        logger.debug('self.model.pre_inter: {}'.format(self.model.pre_inter))
        logger.debug('self.model.post_inter: {}'.format(self.model.post_inter))

        name = maya_name.get_base_name(selected_items[0])
        my_instance = SkinProxyNameInputDialog(name)
        if my_instance.exec_():
            name = my_instance.textValue()

            skin_proxy.create_skin_proxy(
                selected_items,
                pre_inter=self.model.pre_inter,
                post_inter=self.model.post_inter,
                name=name,
                main_axis=self.axis_combo_box.get_axis_vec())
