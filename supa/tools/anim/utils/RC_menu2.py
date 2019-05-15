import sys
import os
import os.path as osp
from functools import partial

import maya.cmds as cmds
import maya.mel as mel

def rc_menuChange():
    # ==========================================================================
    # show at top
    # ==========================================================================
    cb = mel.eval('global string $gChannelBoxName; $temp=$gChannelBoxName;')
    if cb:
        cmds.channelBox(cb, e=True, cat=False)

    # ==========================================================================
    # hack menu
    # ==========================================================================

    mel.eval('catchQuiet(dagMenuProc("",""))')

    mayapath = osp.dirname(osp.dirname(sys.argv[0]))
    path = osp.join(mayapath, 'scripts/others/dagMenuProc.mel')
    if not os.path.isfile(path) and 'MAYA_LOCATION' in os.environ:
        mayapath = os.environ['MAYA_LOCATION']
        path = osp.join(mayapath, 'scripts/others/dagMenuProc.mel')

    f = open(path)
    lines = f.readlines()
    f.close()

    for line in lines:
        if 'global proc dagMenuProc' in line:
            i = lines.index(line)
            break

    cmd = """
    if ((`gmatch $object "*_anim"`) || (`gmatch $object "*:*_anim"`))
    {
        python("rightClicMenu('" + $parent + "', '" + $object + "')");
    } else {
    """
    lines.insert(i + 2, cmd)
    lines.append('}\n')
    dagMenuProc = ''.join(lines)

    mel.eval(dagMenuProc)





