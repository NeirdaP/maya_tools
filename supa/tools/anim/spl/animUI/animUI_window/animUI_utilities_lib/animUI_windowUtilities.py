from PySide import QtCore, QtGui
import os
import sys
def import_commands():
    this_path = os.path.dirname(__file__)
    toReplace = 'animUI_minus\\animUI_window\\animUI_utilities_lib'
    if not 'cgirard' in this_path:
        toReplace = 'animUI\\animUI_window\\animUI_utilities_lib'
    path_snap = this_path.replace(toReplace, '')
    if not path_snap in sys.path:
        sys.path.append(path_snap)
import_commands()

import utilities_lib.window_utilities.UI_premade.error_popup_dialog as error_popup_dialog
import utilities_lib.window_utilities.UI_premade.confirm_dialog     as confirm_dialog


class animUI_windowUtilities:
    ### ADD ###
    def add_iconToBtn(self, btn, path):
        size = btn.size()
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap(path))
        btn.setIcon(icon)
        btn.setIconSize(size)
        return icon

    def add_pixmapToIcon(self, icon, path):
        icon.addPixmap(QtGui.QPixmap(path))

    def add_actionToCheckbox(self, menu, checkboxes):
        for i in range(len(checkboxes)):
            checkableAction = QtGui.QWidgetAction(menu)
            checkableAction.setDefaultWidget(checkboxes[i])
            menu.addAction(checkableAction)

    def add_menuToBtn(self, btn):
        menu = QtGui.QMenu()
        btn.setMenu(menu)
        btn.setPopupMode(QtGui.QToolButton.InstantPopup)
        return menu

    ### CREATE ###
    def create_qvbLayout(self, spacing, marges):
        layout = QtGui.QVBoxLayout()
        layout.setSpacing(spacing)
        layout.setAlignment(QtCore.Qt.AlignTop)
        self.set_contentsMargins(layout, marges)
        return layout

    def create_qvbLayoutWParent(self, spacing, marges, parent):
        layout = QtGui.QVBoxLayout()
        layout.setSpacing(spacing)
        layout.setAlignment(QtCore.Qt.AlignTop)
        self.set_contentsMargins(layout, marges)
        parent.setLayout(layout)
        return layout

    def create_buttonViewCustom(self, parameters):
        btn = QtGui.QPushButton(parameters['label'])
        self.set_widSize(btn, parameters['width'], parameters['height'])
        btn.setFlat(parameters['flat'])
        btn.setCheckable(parameters['checkable'])
        btn.setChecked(parameters['setChecked'])
        return btn

    def create_buttonSized(self, label, width, height):
        btn = QtGui.QPushButton(label)
        self.set_widSize(btn, width, height)
        return btn

    def create_iconButtonSized(self, label, width, height, path_icon):
        btn  = self.create_buttonSized(label, width, height)
        self.add_iconToBtn(btn, path_icon)
        btn.setIconSize(QtCore.QSize(width, height))
        return btn

    def create_icon(self, path):
        icon = QtGui.QIcon()
        icon.addPixmap(QtGui.QPixmap(path))
        return icon

    def create_toolButton(self, label, width, height):
        btn = QtGui.QToolButton()
        btn.setText(label)
        btn.setAutoRaise(True)
        btn.setFixedSize(width, height)
        return btn

    def create_toolIconButton(self, label, width, height, path_icon):
        btn = self.create_toolButton(label, width, height)
        self.add_iconToBtn(btn, path_icon)
        btn.setIconSize(QtCore.QSize(width, height))
        return btn

    def create_labelSized(self, txt, width, height):
        lbl = QtGui.QLabel(txt)
        self.set_widSize(lbl, width, height)
        return lbl

    ### DEFINE ###
    def define_menuCheckBox(self, menu, labels, states):
        all_cBox = []
        for i in range(len(labels)):
            checkBox = QtGui.QCheckBox(labels[i], menu)
            if states[i]:
                checkBox.setChecked(True)
            checkableAction = QtGui.QWidgetAction(menu)
            checkableAction.setDefaultWidget(checkBox)
            menu.addAction(checkableAction)
            all_cBox.append(checkBox)
        return all_cBox

    def define_font(self, wid, size):
        font = QtGui.QFont()
        font.setPixelSize(size)
        wid.setFont(font)

    ### SET ###
    def set_icon(self, wid, icon):
        size = wid.size()
        wid.setIcon(icon)
        wid.setIconSize(size)

    def set_contentsMargins(self, layout, marges):
        layout.setContentsMargins(marges[0], marges[1], marges[2], marges[3])

    def set_widBKGColor(self, wid, colors):
        color_rgb = str(colors[0]) + ', ' + str(colors[1]) + ', ' + str(colors[2])
        wid.setStyleSheet("background-color: rgb(" + color_rgb + ");")

    def set_buttonBKGColor(self, wid, colors, color):
        color_rgb = str(colors[0]) + ', ' + str(colors[1]) + ', ' + str(colors[2])
        wid.setStyleSheet("background-color: rgb(" + color_rgb + "); color:" + color + ";")

    def set_buttonFGColor(self, wid, color):
        wid.setStyleSheet("color: " + color + ";")

    def set_pixmap(self, wid, path):
        wid.setPixmap(QtGui.QPixmap(path))

    def set_widSize(self, wid, width, height):
        if width:
            wid.setFixedWidth(width)
        if height:
            wid.setFixedHeight(height)

    def set_font(self, wid, parameters):
        font = QtGui.QFont()
        prmt = parameters.keys()
        if 'size' in prmt:
            font.setPixelSize(parameters['size'])
        if 'color' in prmt:
            brush = QtGui.QBrush()
            brush.setColor(QtGui.QColor(parameters['color']))
        if 'bold' in prmt:
            font.setBold(True)

        wid.setFont(font)

    def set_scrollWid(self, scrollWidget):
        scroll = QtGui.QScrollArea()
        scroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        scroll.setWidgetResizable(True)
        scroll.setWidget(scrollWidget)
        return scroll
    ### GET ###
    def get_valuesBKG(self, wid):
        color = wid.palette().color(QtGui.QPalette.Background)
        print 'PHOTO ', color.red(), color.green(), color.blue()

    def get_widHeight(self, wid):
        return wid.size().height()

    def get_checkBoxState(self, checkbox):
        state = checkbox.checkState()
        if state == QtCore.Qt.Unchecked:
            return 0
        elif state == QtCore.Qt.Checked:
            return 1

    def set_maxMinValues(self, wid, value):
        wid.setMinimum(-value)
        wid.setMaximum(value)

    def set_maxMinValuesChange(self, wid, value):
        actualVal = wid.value()
        self.set_maxMinValues(wid, value)
        wid.setValue(actualVal)

    def set_valueFromWid(self, wid1, wid2):
        value = wid1.value()
        wid2.setValue(value)

    ### WINDOW RELATED ###
    def get_dockArea(self, window):
        return window.dockArea()

    def close_window(self, window):
        window.close()

    def create_windowError(self, parent, label):
        dial = error_popup_dialog.error_dialog(parent, label)
        dial.show()
        return dial

    def create_windowConfirm(self, parent, label):
        dial = confirm_dialog.confirm_dialog(parent, label)
        dial.show()
        return dial