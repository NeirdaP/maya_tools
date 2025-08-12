from qtpy import QtCore, QtGui
import supa.lib.py_tools.debug_lib as dg


class SplWindowUt(object):
    # TODO: add @staticmethod decorator to all functions, no more self
    def __init__(self):
        '''
        constructor
        '''
        super(SplWindowUt, self).__init__()
        self.debug = 0
        LOGGER.info(2, self.debug, 'spl_windowUt()...')

    def add_iconToBtn(self, btn, path):
        '''
        ADD
        '''
        size = btn.size()
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap(path))
        btn.setIcon(icon)
        btn.setIconSize(size)

        return icon

    def set_iconToBtn(self, btn, icon):
        size = btn.size()
        btn.setIcon(icon)
        btn.setIconSize(size)

    def create_QVBLayoutTop(self, parent, width, spacing):
        '''
        CREATE
        '''
        qvb = QtWidgets.QVBoxLayout()
        # Adjustments
        # parent.setFixedWidth(width)
        parent.sizeHint()
        qvb.setSpacing(spacing)
        qvb.setAlignment(QtCore.Qt.AlignTop)
        qvb.setContentsMargins(0, 0, 0, 0)
        parent.setLayout(qvb)
        return qvb

    def create_QHBLayoutTop(self, parent, width):
        qvb = QtWidgets.QHBoxLayout()
        # Adjustments
        # parent.setFixedWidth(width)
        parent.sizeHint()
        qvb.setContentsMargins(0, 0, 0, 0)
        parent.setLayout(qvb)
        return qvb

    def create_lineEdit(self, isRead):
        wid = QtWidgets.QLineEdit()
        if isRead:
            wid.isReadOnly(True)
        return wid

    def create_toolButton(self, label, width, height):
        btn = QtGui.QToolButton()
        btn.setText(label)
        btn.setAutoRaise(True)
        btn.setFixedSize(width, height)
        btn.sizeHint()
        return btn

    def create_toolIconButton(self, label, width, height, path_icon):
        btn = self.create_toolButton(label, width, height)
        self.add_iconToBtn(btn, path_icon)
        btn.setIconSize(QtCore.QSize(width, height))
        return btn

    def create_scrollMenu(self):
        menu = QtWidgets.QComboBox()
        menu.setEditable(True)
        menu.lineEdit().setReadOnly(True)
        menu.lineEdit().setAlignment(QtCore.Qt.AlignCenter)
        return menu

    def create_fontSize(self, size):
        font = QtGui.QFont()
        font.setPixelSize(size)
        return font

    def create_labelFontSize(self, lbl, size_font):
        wid = QtWidgets.QLabel(lbl)
        font = self.create_fontSize(size_font)
        wid.setFont(font)
        return wid

    def create_buttonColored(self, lbl, c, lblColor):
        button = QtWidgets.QPushButton(lbl)
        color = QtGui.QColor(c[0], c[1], c[2])
        button.setStyleSheet(
            "QWidget { background-color: %s ; color: %s}"
            % (color.name(), lblColor))
        return button

    def fill_comboBox(self, menu, first_item, list_item, actual_item):
        '''
        FILL
        '''
        # On vide le menu
        menu.clear()
        # Le premier item est a titre indicatif : indique a quoi sert ce menu
        if first_item:
            menu.addItem(first_item)
            menu.insertSeparator(1)
        # Puis on rempli le menu avec les vrais items, par ordre alphabetique.
        # Et on centre les textes
        if list_item:
            menu.addItems(sorted(list_item))
            self.set_centerComboBox(menu)
        # On set un item si besoin est
        self.set_itemComboBox(menu, actual_item)

    def set_scrollWid(self, scrollWidget):
        '''
        SET
        '''
        scroll = QtGui.QScrollArea()
        scroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        scroll.setWidgetResizable(True)
        scroll.setWidget(scrollWidget)
        return scroll

    def set_itemComboBox(self, menu, item):
        # Set un item defini dans un cmboBox
        if item:
            indexItem = menu.findText(item, QtCore.Qt.MatchFixedString)
            if indexItem >= 0:
                menu.setCurrentIndex(indexItem)

    def set_centerComboBox(self, menu):
        for i in range(menu.count()):
            menu.setItemData(
                i, QtCore.Qt.AlignCenter, QtCore.Qt.TextAlignmentRole)

    def list_layoutChildren(self, layout):
        list_children = []
        num = layout.count()
        for i in range(num):
            child = layout.itemAt(i)
            widget = child.widget()
            list_children.append(widget)
        return list_children

    def clear_layout(self, layout):
        items = layout.count()
        if items:
            for i in reversed(list(range(items))):
                item = layout.takeAt(0)
                widget = item.widget()
                try:
                    widget.deleteLater()
                except Exception:
                    pass

    def createWinConfirm(self, parent, label):
        '''
        WINDOW CONF
        '''
        spl_confirmDialog(parent, label).show()

    def createWinError(self, parent, label):
        '''
        WINDOW ERROR
        '''
        spl_errorDialog(parent, label).show()


class spl_errorDialog(QtWidgets.QDialog):
    '''
    WINDOW ERROR
    '''
    def __init__(self, *args):
        self.parent, self.label = (var for var in args)

        super(spl_errorDialog, self).__init__(self.parent)
        self.setWindowTitle('Supa Pose Library - ERROR')
        self.setWindowFlags(QtCore.Qt.Popup)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setFixedWidth(300)

        mainLayout = QtWidgets.QVBoxLayout()
        mainLayout.setSpacing(20)
        mainLayout.setAlignment(QtCore.Qt.AlignCenter)

        confirmLbl = QtWidgets.QLabel(self.label)
        confirmLbl.setAlignment(QtCore.Qt.AlignCenter)
        confirmLbl.setWordWrap(True)
        confirmLbl.setFixedWidth(250)
        confBtn = QtWidgets.QPushButton('OK')

        confBtn.setFixedWidth(50)

        mainLayout.addWidget(confirmLbl)
        mainLayout.addWidget(confBtn)
        mainLayout.setAlignment(confBtn, QtCore.Qt.AlignCenter)

        self.setLayout(mainLayout)

        color = QtGui.QColor(155, 28, 28)
        self.setStyleSheet("QWidget { background-color: %s }" % color.name())

        # Commands
        confBtn.connect(
            confBtn, QtCore.SIGNAL("clicked()"), lambda: self.close())


class spl_confirmDialog(QtWidgets.QDialog):
    def __init__(self, *args):
        self.parent, self.label = (var for var in args)
        super(spl_confirmDialog, self).__init__(self.parent)

        self.setWindowTitle('Supa Pose Library - Confirm')
        self.setModal(True)
        self.setFixedWidth(300)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        mainLayout = QtWidgets.QVBoxLayout()
        mainLayout.setSpacing(20)
        mainLayout.setAlignment(QtCore.Qt.AlignCenter)

        confirmLbl = QtWidgets.QLabel(self.label)
        confirmLbl.setAlignment(QtCore.Qt.AlignCenter)
        confirmLbl.setWordWrap(True)
        confirmLbl.setFixedWidth(250)

        layout_button = QtWidgets.QHBoxLayout()
        btn_confirm = QtWidgets.QPushButton('OK')
        btn_cancel = QtWidgets.QPushButton('Cancel')
        layout_button.addWidget(btn_confirm)
        layout_button.addWidget(btn_cancel)

        mainLayout.addWidget(confirmLbl)
        mainLayout.addLayout(layout_button)

        self.setLayout(mainLayout)

        # Commands
        btn_confirm.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.close)
