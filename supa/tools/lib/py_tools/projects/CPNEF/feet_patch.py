import maya.cmds
from supa.tools.lib.py_tools.rigging import snap_items
reload(snap_items)


def patch_foot():

    settings = (
        ('to_snap_with_constraint', True),
        ('to_snap_normally', False)
    )
    for grp, state in settings:
        relatives = maya.cmds.listRelatives(
            grp, c=True, type='transform')
        maya.cmds.select(relatives, replace=True)
        snap_items.snap_by_name_pattern(constraint=state)
