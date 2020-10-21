__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.rig_S3 import ReM_core

def saveOptionToPrefs(name, result, **kwargs):
    """ save options in pref when option changed """
    overwrite = ReM_core.getKwargs(kwargs, 'overwrite', 'o', True)
    exist = mc.optionVar(ex=name)
    if exist and overwrite:
        make = True
    elif exist and not overwrite:
        make = False
    else:
        make = True
    if make:
        if isinstance(result, int):
            mc.optionVar(iv=(name, result))
        else:
            mc.optionVar(sv=(name, result))
