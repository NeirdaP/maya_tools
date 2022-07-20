from __future__ import print_function
from supa.tools import Tool, get_toolbox_for


#  -  IMPORTS  -  #
# import smks_studio.utils.python.install_env  # N1c0
# smks_studio.utils.python.install_env.install_python_environment()  # N1c0
# from PySide2 import QtWidgets, QtGui, QtCore  # N1c0
# from PySide2.QtGui import QColor  # N1c0
# try:
#     from maya import cmds
#     print('\n' * 3 + "   _________\n  /        /\n /  Maya  /\n/________/\n")
# except:
#     print("\n\npas Maya\n\n")

# import time  # N1c0
# from datetime import datetime as dt  # N1c0
# import sys
# import os

# from smks_studio.resources import gui  # Import resources, Do not remove
# from smks_studio.resources import flow
# from smks_studio.resources import status

# print("Import de smks_core ... ", end='')
# import smks_core
# from smks_core.naming_conventions import _abstract_naming_convention
# print("et de _abstract_naming_convention reussi !")
#  -  IMPORTS  -  #


class Checks(Tool):
    def __init__(self, toolbox):
        super(Checks, self).__init__(toolbox)
        self.view = None

    def title(self):
        return "Checks"

    def color(self):
        return 166, 83, 0

    def icon(self):
        return "checks"

    def run(self, session, environment, context_oid):
        """

        :param session:
        :type session:
        :param environment:
        :type environment:
        :param context_oid:
        :type context_oid:
        :return:
        :rtype:
        """

        # from kabaret.app import resources

        # import imp
        #
        # imp.reload(flow)
        # imp.reload(gui)

        from supa.lib.py_tools.features import sanity_check
        from supa.lib.py_tools.features.sanity_check import view
        from supa.lib.py_tools.features.sanity_check import controller
        from supa.lib.py_tools.features.sanity_check.controller import Check
        self.controller = controller.Controller()
        self.view = self.controller.get_view()
        self.view.show()


##################################################################


Checks(get_toolbox_for(__file__))
