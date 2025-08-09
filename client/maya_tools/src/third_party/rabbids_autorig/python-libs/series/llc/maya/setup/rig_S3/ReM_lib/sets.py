__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import maya.cmds as mc


def removeSets(*sets, **kwargs):
    # init
    sets = ReM_core.convertToList(sets)
    recursive = ReM_core.getKwargs(kwargs, 'recursive', 'r', True)
    # remove sets
    for s in sets:
        if mc.objExists(s) and mc.objectType(s) == 'objectSet':
            childs = [o for o in mc.sets(s, q=True) if mc.objectType(o) == 'objectSet']
            mc.delete(s)
            if recursive and childs:
                removeSets(childs)