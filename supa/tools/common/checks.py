from __future__ import print_function

from supa.tools import Tool, get_toolbox_for

#  -  IMPORTS  -  #
import smks_studio.utils.python.install_env  # N1c0

smks_studio.utils.python.install_env.install_python_environment()  # N1c0

from PySide2 import QtWidgets, QtGui, QtCore  # N1c0
from PySide2.QtGui import QColor  # N1c0

try:
    from maya import cmds
    print('\n' * 3 + "   _________\n  /        /\n /  Maya  /\n/________/\n")
except:
    print("\n\npas Maya\n\n")

import time  # N1c0
from datetime import datetime as dt  # N1c0
import sys
import os

# from smks_studio.resources import gui  # Import resources, Do not remove
# from smks_studio.resources import flow
# from smks_studio.resources import status

print("Import de smks_core ... ", end='')
import smks_core
from smks_core.naming_conventions import _abstract_naming_convention
print("et de _abstract_naming_convention reussi !")
#  -  IMPORTS  -  #


class Checks(Tool):

    def title(self):
        return "Checks"

    def color(self):
        return 166, 83, 0

    def icon(self):
        return "checks"

    def run(self, session, environment, context_oid):

        # from kabaret.app import resources

        # import imp
        #
        # imp.reload(flow)
        # imp.reload(gui)

        from supa import resources

        kabaret_widget = new_widget(QtWidgets.QWidget)
        kabaret_widget.setWindowFlags(kabaret_widget.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)

        my_layout = QtWidgets.QVBoxLayout(kabaret_widget)

        tabs = new_widget(TabWidget)

        test_tab = new_widget(QtWidgets.QWidget)
        test_button = new_widget(QtWidgets.QPushButton, "Nice Cube")
        test_layout = QtWidgets.QVBoxLayout(test_tab)
        test_tab.setLayout(test_layout)
        test_layout.addWidget(test_button)

        bg_color_tab = new_widget(QtWidgets.QWidget)  # N1c0
        bg_color_button = new_widget(QtWidgets.QPushButton, "Open Bg Colors")  # N1c0
        bg_color_layout = QtWidgets.QVBoxLayout(bg_color_tab)  # N1c0
        bg_color_tab.setLayout(bg_color_layout)  # N1c0
        bg_color_layout.addWidget(bg_color_button)  # N1c0

        checks_tab = new_widget(QtWidgets.QWidget)  # N1c0
        checks_layout = QtWidgets.QVBoxLayout(checks_tab)  # N1c0
        checks_tab.setLayout(checks_layout)  # N1c0

        add_check_button("Check objects names", checks_layout, Check.name)  # N1c0
        add_check_button("Check objects positions", checks_layout, Check.position)  # N1c0
        add_check_button("Check objects rotations", checks_layout, Check.rotation)  # N1c0

        tabs.addTab(test_tab, QtGui.QIcon(resources.get_file_path('icons', 'model')), "Test blocs")  # N1c0
        tabs.addTab(checks_tab, QtGui.QIcon(resources.get_file_path('icons', 'clipboard')), "Checks")  # N1c0
        tabs.addTab(bg_color_tab, QtGui.QIcon(resources.get_file_path('icons', 'rainbow')), "Bg Color")  # N1c0

        kabaret_widget.layout = my_layout
        kabaret_widget.layout.addWidget(tabs)

        test_button.clicked.connect(my_blender_function)  # N1c0
        bg_color_button.clicked.connect(open_color_window)  # N1c0

        kabaret_widget.setWindowTitle("Kabaret Context")

        kabaret_widget.setMinimumWidth(350)

        kabaret_widget.setWindowIcon(QtGui.QIcon(resources.get_file_path('icons', 'k_snapshot')))

        kabaret_widget.show()


##################################################################

_main_window = None
_application = None
_widgets = list()


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        QtWidgets.QMainWindow.__init__(self, parent)
        self.setWindowTitle("Blender Kabaret Context")
        self.resize(800, 700)
        self.setDockNestingEnabled(True)

        central = QtWidgets.QLabel()
        self.setCentralWidget(central)

        self.closed = False

        self.settings = QtCore.QSettings('Supamonks', 'Blender')
        geometry = self.settings.value('geometry', '')
        if geometry:
            self.restoreGeometry(geometry)

    def save_geometry(self):
        geometry = self.saveGeometry()
        self.settings.setValue('geometry', geometry)

    def closeEvent(self, event):
        for dock in self.findChildren(QtWidgets.QDockWidget):
            dock.close()

        self.closed = True

        self.save_geometry()

        return QtWidgets.QMainWindow.closeEvent(self, event)

    def event(self, event):
        if event.type() == QtCore.QEvent.WindowActivate:
            for dock in self.findChildren(QtWidgets.QDockWidget):
                # dock.activate()
                pass

        return QtWidgets.QMainWindow.event(self, event)


def ensure_qapplication():
    """
    Ensures that a QApplication instance exists
    """
    global _application

    if _application is not None:
        return _application

    _application = QtWidgets.QApplication.instance()
    if _application is None:
        _application = QtWidgets.QApplication([])

    return _application


def prevent_deletion(widget):
    """
    Registers a widget to prevent its garbage collection

    :param widget: an instance of any subclass of QWidget
    """
    global _widgets
    if widget not in _widgets:
        _widgets.append(widget)


def new_widget(widget_class, *args, **kwargs):
    """
    Creates an instance of the given widget class and returns it
    Also ensures a QApplication exists, and it's QLoopEvent is handled by a Blender handler

    :param widget_class: class of the widget (any subclass of QWidget)
    :param args: positional arguments for widget creation
    :param kwargs: named arguments for widget creation
    :return: the newly created widget
    """
    # TODO : Cleanup _widgets using https://shiboken.readthedocs.io/en/latest/shibokenmodule.html
    ensure_qapplication()
    new_widget = widget_class(*args, **kwargs)
    prevent_deletion(new_widget)
    # ensure_event_loop()

    return new_widget


# ------------------------------------------------------------ #
def my_blender_function():#adapte a Maya
    for i in range(10):
        #bpy.ops.mesh.primitive_cube_add(size=2, enter_editmode=False, align='WORLD', location=(i, i, i), scale=(1, 1, 1))
        cube = cmds.polyCube()[0]
        cmds.xform(cube, translation=(i, i, i), worldSpace=True)
# ------------------------------------------------------------ #


class TabBar(QtWidgets.QTabBar):
    def tabSizeHint(self, index):
        s = QtWidgets.QTabBar.tabSizeHint(self, index)
        s.transpose()
        return s

    def paintEvent(self, event):
        painter = QtWidgets.QStylePainter(self)
        opt = QtWidgets.QStyleOptionTab()

        for i in range(self.count()):
            self.initStyleOption(opt, i)
            painter.drawControl(QtWidgets.QStyle.CE_TabBarTabShape, opt)
            painter.save()

            s = opt.rect.size()
            s.transpose()
            r = QtCore.QRect(QtCore.QPoint(), s)
            r.moveCenter(opt.rect.center())
            opt.rect = r

            c = self.tabRect(i).center()
            painter.translate(c)
            painter.rotate(90)
            painter.translate(-c)
            painter.drawControl(QtWidgets.QStyle.CE_TabBarTabLabel, opt);
            painter.restore()


class TabWidget(QtWidgets.QTabWidget):
    # QTabWidget override to look like Blender preferences
    def __init__(self, *args, **kwargs):
        QtWidgets.QTabWidget.__init__(self, *args, **kwargs)
        self.setTabBar(TabBar(self))
        self.setTabPosition(QtWidgets.QTabWidget.West)
        self.setTabShape(QtWidgets.QTabWidget.Rounded)


##################################################################

# ------------------------------------------------------------ #
class ColorsWindow(QtWidgets.QMainWindow):

    def __init__(self):
        print("ColorsWindow __init__")
        super(ColorsWindow, self).__init__()
        width = 500
        height = 250
        self.setFixedSize(width, height)
        self.setWindowTitle("Color Window")

        coucou_widget = QtWidgets.QLabel("Coucou ! La fenetre est de couleur :")
        coucou_widget.setMargin(2)
        coucou_widget.setIndent(5)
        self.setMenuWidget(coucou_widget)

        self.couleur_widget = QtWidgets.QLabel("La fenetre est de couleur : white")
        self.couleur_widget.setMargin(2)
        self.couleur_widget.setIndent(5)
        self.setMenuWidget(self.couleur_widget)

        self.list_buttons = []

    def _handle_button_clicked(self, button, color, text=""):
        print(text)
        color_rgb = QtGui.QColor(color)
        # print(color_rgb,end='\t')
        color_rgba = (QColor.redF(color_rgb), QColor.greenF(color_rgb), QColor.blueF(color_rgb), 1)
        # print(color_rgba)
        # # bpy.data.worlds["World"].node_tree.nodes["Background"].inputs[0].default_value = color_rgba
        cmds.displayRGBColor('background', QColor.redF(color_rgb), QColor.greenF(color_rgb), QColor.blueF(color_rgb))
        # self.setStyleSheet("background-color: " + color)
        self.couleur_widget.setText("La fenetre est de couleur : " + str(color))
        # if color in (
        #         "black", "blue", "brown", "crimson", "indigo", "blueviolet", "dimgray", "dimgrey", "firebrick",
        #         "maroon",
        #         "mediumblue", "midnightblue", "navy", "purple", "saddlebrown", "sienna", "slateblue", "slategray",
        #         "slategrey",
        #         "transparent",) \
        #         or color.startswith("dark"):
        #     self.couleur_widget.setStyleSheet("color: white")
        # else:
        #     self.couleur_widget.setStyleSheet("color: black")
        # if color in ("darkturquoise", "darkgray", "darkkhaki", "darkorange", "darksalmon", "darkseagreen",):
        #     self.couleur_widget.setStyleSheet("color: black")

    def _create_button(self, X, Y, i, j):
        lencolors = len(QtGui.QColor.colorNames()) - 1
        numero = j + Y * i
        if numero < lencolors:
            # print("_create_button ", (3 - len(str(numero))) * "0", numero, sep='', end='   ')  # debug
            num_button = QtWidgets.QPushButton(str(numero))
            # couleur = QtGui.QColor.colorNames()[random.randint(0, lencolors)]
            couleur = QtGui.QColor.colorNames()[numero % lencolors]
            num_button.setStyleSheet("background-color: " + couleur)
            num_button.clicked.connect(lambda
                                           clicked=False,
                                           text="button " + str(numero)
                                                + " pressed\t  at\t" + "i: " + str(i) + "\tj: " + str(j)
                                                + "\t\tcolor " + couleur + " " * (15 - len(couleur)) + " set on window",
                                           color=couleur: self._handle_button_clicked(num_button, color, text)
                                       )
            return num_button
        else:
            return None


def open_color_window():
    # app = ensure_qapplication()
    # print("app normale")
    # app.setStyle(QtWidgets.QStyleFactory.create("Fusion"))
    # print("app.setStyle(QtWidgets.QStyleFactory.create(\"Fusion\"))")

    window = ColorsWindow()

    print("avant button_layout")
    button_layout = QtWidgets.QGridLayout()
    button_widget = QtWidgets.QWidget()
    window.setCentralWidget(button_widget)
    button_widget.setLayout(button_layout)
    print("apres button_layout")

    X = 10
    Y = 15

    for i in range(X):
        for j in range(Y):
            num_button = window._create_button(X, Y, i, j)
            if num_button != None:
                button_layout.addWidget(num_button, i, j)
                window.list_buttons.append(num_button)
    print("end of creating buttons")

    window.show()

    # app.exec_()
    print("Execution lancee")


# ------------------------------------------------------------ #
class CheckWindow(QtWidgets.QMainWindow):

    def __init__(self, check_name):  # def __init__(self, check_name: str):
        print("CheckWindow __init__", get_time_str(precision=6))
        super(CheckWindow, self).__init__()

        self.setWindowTitle("Check Window : " + check_name)
        self.check_name = check_name  # TODO : utiliser pour enlever les parametres inutiles dans les fonctions
        self.list_checks = []  # TODO : utiliser pour enlever les parametres inutiles dans les fonctions

        self.QTable_check = None
        self.QTable_check_len = 0
        self.width_column_name = 0
        self.width_columnsXYZ = 60
        self.width_column_warn = 90


    def handle_selection(self, row=None, column=None):
        # print(row, column, "selected","\ttext :",self.QTable_check.item(row, column).text())
        first = True
        for item in self.QTable_check.selectedItems():
            if item.column() == 0:
                if first:
                    cmds.select(item.text(), r=True)
                    first = False
                else:
                    cmds.select(item.text(), add=True)
                print(item.text(),end='  ')
        print()

    def fillQTable(self, list_checks, name_check, layout=None):  # def fillQTable(self, list_checks, name_check, layout: QtWidgets.QLayout = None):
        self.list_checks = list_checks
        self.QTable_check = QtWidgets.QTableWidget(len(list_checks) - 1, 5)
        self.QTable_check.itemSelectionChanged.connect(self.handle_selection)
        self.QTable_check_len = len(list_checks)-1
        self.QTable_check.setHorizontalHeaderLabels(["Name", "X", "Y", "Z", "Warning"])
        if name_check == "name":
            self.width_columnsXYZ = 0
            # self.width_column_warn = 0

        for row in range(len(list_checks) - 1):
            print("check_item :", list_checks[row])
            self.setQTableRow(list_checks[row], row)

        if layout is None:
            return list_checks[-1]
        else:
            layout.addWidget(self.QTable_check)
            layout.addWidget(QtWidgets.QLabel(list_checks[-1][0]))

    def setQTableRow(self, row_list, row):  # def setQTableRow(self, row_list: list, row: int):
        if self.QTable_check is not None:
            for col in range(len(row_list)):
                new_item = QtWidgets.QTableWidgetItem(row_list[col])
                if col > 0: new_item.setTextAlignment(QtCore.Qt.AlignVCenter | QtCore.Qt.AlignHCenter)  # centre le text sauf le nom qui reste a gauche
                self.QTable_check.setItem(row, col, new_item)
        self.width_column_name = max(self.width_column_name, len(row_list[0]))

    def ok_button(self, layout=None):
        ok_button_widget = QtWidgets.QPushButton("OK")
        ok_button_widget.clicked.connect(lambda poubelle="dechet": self.close())
        if layout is None:
            return ok_button_widget
        else:
            layout.addWidget(ok_button_widget)

    def sel_buttons(self, layout=None):
        menu_layout = QtWidgets.QHBoxLayout()
        all_button = QtWidgets.QPushButton("All")
        selected_button = QtWidgets.QPushButton("Selected")
        warning_button = QtWidgets.QPushButton("Warning")
        all_button.clicked.connect(lambda check=self.check_name: check_all_objects(check, "", False))
        selected_button.clicked.connect(lambda check=self.check_name: check_all_objects(check, "", True))
        warning_button.clicked.connect(lambda check=self.check_name: check_all_objects(check, "", False, True))
        menu_layout.addWidget(all_button)
        menu_layout.addWidget(selected_button)
        menu_layout.addWidget(warning_button)
        if layout is None:
            return menu_layout
        else:
            layout.addLayout(menu_layout)

    def resizeCheckColumns(self):
        self.QTable_check.setColumnWidth(0, int(self.width_column_name*7.2))  # Name
        self.QTable_check.setColumnWidth(1, self.width_columnsXYZ)  # X
        self.QTable_check.setColumnWidth(2, self.width_columnsXYZ)  # Y
        self.QTable_check.setColumnWidth(3, self.width_columnsXYZ)  # Z
        self.QTable_check.setColumnWidth(4, self.width_column_warn)  # Warning

    def resizeCheckWindow(self):
        width = int((self.width_column_name*7.2)
                    + (self.width_columnsXYZ*3)
                    + self.width_column_warn
                    + 45
                    + len(str(self.QTable_check_len))*7.2)
        self.setMinimumWidth(290)
        height = 113+30+self.QTable_check_len*30
        if height > 600: height = 600
        self.setMinimumHeight(170+30)
        self.resize(width, height)

    def colorCheckWindow(self, action="warn", item=(None,None)):
        warn_color = QtGui.QColor(166, 83, 0)  # QtGui.QColor(255, 205, 91)
        clean_color = QtGui.QColor(255, 255, 255)
        if action == "warn":
            if item != (None,None):
                self.QTable_check.item(item[0], item[1]).setBackground(warn_color)
            elif self.check_name != "name" or True:  # tout le temps execute
                for row in range(self.QTable_check_len):
                    if len(self.list_checks[row]) == 5:  # donc y'a un warn
                        for col in range(5):
                            self.QTable_check.item(row, col).setBackground(warn_color)
        elif action == "clean":
            if item != (None,None):
                self.QTable_check.item(item[0], item[1]).setBackground(clean_color)
            elif self.check_name != "name"or True:  # tout le temps execute
                for row in range(self.QTable_check_len):
                    for col in range(5):
                        self.QTable_check.item(row, col).setBackground(clean_color)
            else:  # pas utile pour l'instant
                for row in range(self.QTable_check_len):
                    for col in range(1):
                        self.QTable_check.item(row, col).setBackground(clean_color)


    def __del__(self):
        nbtiret = len("deleting " + str(self))
        print(nbtiret*'-', "\ndeleting ", self, " at ", get_time_str(precision=6), '\n', nbtiret*'-', sep='')

    def closeEvent(self, event):
        print(event)
        super(CheckWindow, self).closeEvent(event)


def open_check_window(check_name="", list_checks=("coucou","test")):  # open_check_window(check_name: str, list_checks: List[str])
    """Opens the check window by launching all the functions necessary for its proper functioning.
    Be careful, the "OK" button is used to keep the window open. Do not remove it if you do not have a
    solution to fulfill its function.

    :param check_name: [ParamDescription], defaults to [DefaultParamVal]
    :type check_name: str
    :param list_checks: test description
    :type list_checks: list
    """

    window = CheckWindow(check_name)

    main_layout = QtWidgets.QVBoxLayout(window)

    window.sel_buttons(main_layout)
    window.fillQTable(list_checks, check_name, main_layout)
    window.resizeCheckColumns()
    window.resizeCheckWindow()
    window.colorCheckWindow()

    main_layout.addWidget(window.ok_button())

    main_widget = new_widget(QtWidgets.QWidget)
    window.setCentralWidget(main_widget)
    main_widget.setLayout(main_layout)

    window.show()

    print("Fenetre check ouverte", get_time_str(precision=6))


class Check:
    name = "name"
    position = "position"
    rotation = "rotation"


def check_all_objects(check_type=Check.name, text="", selected=False, only_warnings=False):
    """According to the check_type parameter, launches the associated check, adds all the checks
    in the list_checks list, sets the warnings at the same time, then calls open_check_window.

    :param check_type: The type of check to be performed, defaults to Check.name
    :type check_type: Check
    :param text: No longer used for the moment but kept to maintain compatibility with the other codes, defaults to ""
    :type text: str
    :param selected: True to process only selected objects in the scene in Maya, False otherwise, defaults to False
    :type selected: bool
    :param only_warnings: True to only process objects with a warning, False otherwise, defaults to False
    :type only_warnings: bool
    """

    print("\nappel check_all_objects(", check_type, ",", text, ",", selected, ",", only_warnings, ")")

    test_naming_conventions()

    list_checks = []

    arrondi = 4
    decal = 6 + arrondi
    warnings = 0
    cases = 0
    warning_bool = None

    max_len_name = 0
    for asset in cmds.ls(selection=selected, type="transform"):
        max_len_name = max(max_len_name, len(asset))

    for asset in cmds.ls(selection=selected, type="transform"):
        cases += 1
        if check_type is Check.name:
            warning_bool = '|' in asset
            print(asset)
            list_checks.append([asset, "", "", ""])
        if check_type is Check.position:
            locaX = str(round(cmds.getAttr(asset + ".tx"), arrondi))
            locaY = str(round(cmds.getAttr(asset + ".ty"), arrondi))
            locaZ = str(round(cmds.getAttr(asset + ".tz"), arrondi))
            loca = " X = " + locaX + " " * (decal - len(locaX)) + " Y = " + locaY + " " * (
                    decal - len(locaY)) + " Z = " + locaZ + " " * (decal - len(locaZ))
            warning_bool = abs(cmds.getAttr(asset + ".tx")) + abs(cmds.getAttr(asset + ".ty")) + abs(
                cmds.getAttr(asset + ".tz")) != 0.
            print(asset, ":", " " * (max_len_name - len(asset)), loca, "\t<-- warning"*warning_bool)
            # print(asset + " : " + " " * (max_len_name - len(asset)) + loca + "\t<-- warning" * warning_bool)
            list_checks.append([asset, locaX, locaY, locaZ])
        if check_type is Check.rotation:
            rotaX = str(round(cmds.getAttr(asset + ".rx"), arrondi))
            rotaY = str(round(cmds.getAttr(asset + ".ry"), arrondi))
            rotaZ = str(round(cmds.getAttr(asset + ".rz"), arrondi))
            rota = " X = " + rotaX + " " * (decal - len(rotaX)) + " Y = " + rotaY + " " * (
                    decal - len(rotaY)) + " Z = " + rotaZ + " " * (decal - len(rotaZ))
            warning_bool = abs(cmds.getAttr(asset + ".rx")) + abs(cmds.getAttr(asset + ".ry")) + abs(
                cmds.getAttr(asset + ".rz")) != 0.
            print(asset, ":", " " * (max_len_name - len(asset)), rota, "\t<-- warning"*warning_bool)
            # print(asset + " : " + " " * (max_len_name - len(asset)) + rota + "\t<-- warning" * warning_bool)
            list_checks.append([asset, rotaX, rotaY, rotaZ])

        if warning_bool:
            list_checks[-1].append("<-- warning")
            warnings += 1
            warning_bool = False  # reinitialisation
        else:
            if only_warnings:
                print(list_checks.pop(), "pop")
                cases -= 1

    if check_type is Check.name:
        print(str(len(list_checks)) + " objects checked")
        list_checks.append([str(len(list_checks)) + " objects checked"])
    else:
        print(str(warnings) + " warnings out of " + str(cases) + " cases tested in " + check_type)
        list_checks.append([str(warnings) + " warnings out of " + str(cases) + " cases tested in " + str(check_type)])

    open_check_window(str(check_type), list_checks)


def test_naming_conventions():
    from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
    naming_convention = DEFAULT_NAMING_CONVENTION
    my_name_list = cmds.ls(type='transform')
    exceptions = []
    for item in my_name_list:
        print(item)
        try:
            type_part = naming_convention.get_type_part(item)
        except Exception as e:
            exceptions.append(e)

    if exceptions:
        for exception in exceptions:
            print(exception)


def add_check_button(title, layout, check_input, text2print=""):  # def add_check_button(title: str, layout: QtWidgets.QLayout, check_input: Check, text2print: str = ""):
    new_check_button = new_widget(QtWidgets.QPushButton, title)
    layout.addWidget(new_check_button)
    new_check_button.clicked.connect(lambda check_type=check_input,
                                            text=text2print:
                                     check_all_objects(check_type, text))


# ------------------------------------------------------------ #
def get_time_str(now=dt.now(), precision=3):  # def get_time_str(now: dt = dt.now(), precision: int = 3):
    temps = (str(now)).split()  # temps = ['AAAA-MM-JJ','hh:mm:ss.micro secondes']
    temps[1] = temps[1].split('.')  # temps = ['AAAA-MM-JJ',['hh:mm:ss','micro secondes']]
    temps = [temps[0],temps[1][0] + str(round(float("0." + temps[1][1]), precision))[1:]]  #temps = ['AAAA-MM-JJ','hh:mm:ss.ms']
    temps[0] = temps[0].split('-')  # temps = ['AAAA','MM','JJ'],['hh:mm:ss.ms']
    temps = ' ' + ' '.join(('/'.join((temps[0][2], temps[0][1], temps[0][0])), temps[1]))
    # temps = 'JJ/MM/AAAA hh:mm:ss.ms'
    return temps


##################################################################


Checks(get_toolbox_for(__file__))
