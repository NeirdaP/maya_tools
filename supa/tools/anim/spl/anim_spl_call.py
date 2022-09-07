import sys

from qtpy import QtGui, QtCore, QtWidgets


def spl_run():
    from . import spl_window.supaPoseLib_call as spl_call
    spl_call.spl_run()


# -----------------------
# DEFINE VERSION
def choose_spl_version(value):
    global SPL_VERSION

    name_version = {0:'OLD', 1:'NEW'}
    print(('[SPL] Defining spl version to %s' % (name_version[value],)))

    SPL_VERSION = value


def anim_spl_call():
    spl_run()
