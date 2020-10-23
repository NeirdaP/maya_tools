# coding: utf-8
import sys
import maya.cmds as mc
from uas.common import exception_utils
from maya import OpenMaya
import maya.api.OpenMaya as OpenMayaP
# from uas.maya.common import utils as maya_utils
from uas.common import exception_utils


def undoable(function):
    """ :author:  Remy Dereux
    a decorator that will make commands undoable in maya """
    def undo_function(*args, **kwargs):
        mc.undoInfo(openChunk=True)
        functionReturn = None
        try:
            functionReturn = function(*args, **kwargs)
        except:
            print sys.exc_info()[1]
        finally:
            mc.undoInfo(closeChunk=True)
            return functionReturn
    return undo_function

"""
from series.llc.maya.setup.autorig.library import functionsLib
@functionsLib.undoable
"""

def debug(function):
    try:
        function()
    except:
        print exception_utils.FormatException()

def name_to_node_api2(name):
    ## ABernardi
    #### convert name to openMayaPython object
    try:
        selectionList = OpenMayaP.MSelectionList()
        selectionList.add(name)
        return selectionList.getDagPath(0)
    except:
        raise RuntimeError('maya.api.OpenMaya.MDagPath() failed on %s' % name)