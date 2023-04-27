import maya.cmds as cmds
import maya.mel as mel


def rightClicMenu(menu, obj):
    from supa.tools.anim.utils.RC_commands import rightClic_commands as rcc


    node = obj.split('.')[0]
    # RADIAL MENU
    itemLabel = ['Mirror Pose', 'Reverse Pose', 'switchIKFK', 'Reverse Sel', 'Mirror Sel']
    itemCmds  = ['from supa.tools.anim.utils.RC_commands import rightClic_commands as rcc; rcc().mirrorReversePose("mirror")', 'from supa.tools.anim.utils.RC_commands import rightClic_commands as rcc; rcc().mirrorReversePose("flip")', 'from supa.tools.anim.utils.RC_commands import rightClic_commands as rcc; rcc().switchIKFK()', 'from supa.tools.anim.utils.RC_commands import rightClic_commands as rcc; rcc().mirrorReverseSel("flip")', 'from supa.tools.anim.utils.RC_commands import rightClic_commands as rcc; rcc().mirrorReverseSel("mirror")']
    itemPos   = ['NE', 'E', 'S', 'W', 'NW']

    for i in range(len(itemLabel)):
        command = lambda : itemCmds[i]
        cmds.menuItem(l=itemLabel[i], rp=itemPos[i], c=itemCmds[i], p=menu)  # c=itemCmds[i]

    # LIST MENU
    # object name
    ctrlName = node.split(':')[-1]
    cmds.menuItem(label=ctrlName, boldFont=True, parent=menu)
    cmds.menuItem(divider=True, parent=menu)

    # Reset Attributs
    cmds.menuItem(label='Reset Attributs', c=lambda x: rcc().resetAttributs(), parent=menu)
    rcc().parentSwitch(menu)
    cmds.menuItem(divider=True, parent=menu)

    # Select All
    cmds.menuItem(label='Select All Controls', c=lambda x: rcc().selectAll(), parent=menu)


def run():
    import sys
    import os
    import os.path as osp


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
    if ((`gmatch $object "*_anim"`) || (`gmatch $object "*:*_anim"`)  ||  (`objExists ($object + ".isAnim")`) )
    {
        python("from supa.tools.anim.utils.RC_menu import rightClicMenu; rightClicMenu('" + $parent + "', '" + $object + "')");
    } else {
    """
    lines.insert(i + 2, cmd)
    lines.append('}\n')
    dagMenuProc = ''.join(lines)

    mel.eval(dagMenuProc)
