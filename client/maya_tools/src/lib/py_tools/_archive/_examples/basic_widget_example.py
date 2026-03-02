# Import modules
from qtpy import QtWidgets, QtCore
from maya import OpenMayaUI as omui

# Core - Qt
from smks_core.src.qt.utils import get_wrap_instance

# 1. Handle Shiboken (for wrapInstance)
wrapInstance = get_wrap_instance()

# Get Maya Main Window
mayaMainWindowPtr = omui.MQtUtil.mainWindow()
mayaMainWindow = wrapInstance(int(mayaMainWindowPtr), QtWidgets.QWidget)


class MyFirstUI(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        # Inherit Mother class (QWidget) behavior
        super(MyFirstUI, self).__init__(*args, **kwargs)

        # Parent widget under Maya main window (so that UI disapears when
        # reducing Maya Window)
        self.setParent(mayaMainWindow)
        self.setWindowFlags(QtCore.Qt.Window)

        # Set the UI Window's title
        self.setWindowTitle('My First Ui Title :)')

        # Create a new Layout to hold Widgets (UI elements)
        self.setLayout(QtWidgets.QVBoxLayout())

        # Create a button
        my_first_button = QtWidgets.QPushButton('My First Button')

        # Attache my_first_button_callback to button clicked event
        my_first_button.clicked.connect(self.my_first_button_callback)

        # declare that my_first_button should be display in MyFirstUI's
        # main layout (self.layout())
        self.layout().addWidget(my_first_button)

    def my_first_button_callback(self):
        # script executed when clicking my_first_button
        # (since it's connected in the clicked event)
        print('Running my_first_button_callback! :D')


# Create an instance of MyFirstUI and store it inside my_first_instance
# variable
my_first_instance = MyFirstUI()

# display the instance using show() method
my_first_instance.show()
