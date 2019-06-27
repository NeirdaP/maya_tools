from qtpy import QtCore, QtGui, QtWidgets

from ..animUI_utilities_lib.animUI_variables        import animUI_variables        as var
from ..animUI_utilities_lib.animUI_generalUtilities import animUI_generalUtilities as gut
from ..animUI_utilities_lib.animUI_windowUtilities  import animUI_windowUtilities  as wut


class animUI_allModel_dialog(QtWidgets.QDialog):
    def __init__(self, *args):
        self.parent = args[0]

        super(animUI_allModel_dialog, self).__init__(parent=self.parent)
        self.setWindowTitle("animUI - Load All Model")
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setModal(True)
        self.setMinimumHeight(300)
        self.resize(150, 100)

        #
        self.path_modelRoot = var().path_modelShapesRoot()
        self.projectSetted  = False
        self.project        = ''
        self.path_icon      = var().path_iconDefault()
        #

        self.layout_main = wut().create_qvbLayout(5, [5,5,5,10])
        self.setLayout(self.layout_main)

        self.layout_arrow = QtWidgets.QHBoxLayout()
        self.btn_return   = wut().create_toolIconButton('R', 25, 25, self.path_icon + '\\mainUtilities_icons\\animUI_mu_goLeft_pic.png')
        self.btn_forward  = wut().create_toolIconButton('F', 25, 25, self.path_icon + '\\mainUtilities_icons\\animUI_mu_goRight_pic.png')
        self.set_btn_enable(return_state=False, forward_state=False)
        self.layout_arrow.addWidget(self.btn_return, 0, QtCore.Qt.AlignLeft)
        self.layout_arrow.addWidget(self.btn_forward, 0, QtCore.Qt.AlignRight)

        self.line_project = QtWidgets.QLabel('')
        wut().set_font(self.line_project, {'size': 15})
        self.line_project.setAlignment(QtCore.Qt.AlignCenter)

        self.list_models  = QtWidgets.QListWidget()

        self.list_models.isSortingEnabled()
        self.list_models.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.scroll       = wut().set_scrollWid(self.list_models)

        layout_close      = QtWidgets.QHBoxLayout()
        btn_confirm       = QtWidgets.QPushButton('Confirmer')
        btn_cancel        = QtWidgets.QPushButton('Annuler')
        layout_close.addWidget(btn_confirm)
        layout_close.addWidget(btn_cancel)

        self.layout_main.addLayout(self.layout_arrow)
        self.layout_main.addWidget(self.line_project)
        self.layout_main.addWidget(self.scroll)
        self.layout_main.addLayout(layout_close)

        btn_confirm.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.close)


        self.fill_list(fillProject=True)
        self.list_models.itemDoubleClicked.connect(self.load_char)
        self.btn_return.clicked.connect(self.go_backToRoot)
        self.btn_forward.clicked.connect(self.go_backToProject)

    def get_model(self): # NEED IT
        item  = self.list_models.currentItem()
        path_model = ''
        if item:
            char = item.text()
            path_model = var().path_modelShapesAsset(self.project, char)
        return path_model

    def set_btn_enable(self, return_state=False, forward_state=False):
        self.btn_return.setEnabled(return_state)
        self.btn_forward.setEnabled(forward_state)

    def go_backToRoot(self):
        self.fill_list(fillProject=True)
        self.set_btn_enable(forward_state=True)
        self.projectSetted = False
        self.line_project.setText('')

    def go_backToProject(self):
        self.fill_list(fillChar=True)
        self.set_btn_enable(return_state=True)
        self.projectSetted = True
        self.line_project.setText(self.project)

    def update_list(self, data):
        self.list_models.clear()
        for n in sorted(data):
            item = QtWidgets.QListWidgetItem(n)
            wut().set_font(item, {'size': 13})
            item.setTextAlignment(QtCore.Qt.AlignCenter)
            self.list_models.addItem(item)

    def load_char(self):
        item = self.list_models.currentItem()

        if self.projectSetted:
            char = item.text()
            path_project = var().path_modelShapesAsset(self.project, char)
            self.line_project.setText('')
        else:
            self.project = item.text()
            self.line_project.setText(self.project)
            self.fill_list(fillChar=True)
            self.projectSetted = True
            self.set_btn_enable(return_state=True)

    def fill_list(self, fillProject=False, fillChar=True):
        all_names = []
        if fillProject:
            all_names = gut().get_allFolders(self.path_modelRoot)
        else:
            all_files = gut().get_allFiles(var().path_modelShapes(self.project), 'py')

            for f in all_files:
                raw   = f.split('\\')[-1]
                parts = (raw.replace('.py', '')).split('_')
                name  = '_'.join(parts[2:])
                all_names.append(name)

        self.update_list(all_names)