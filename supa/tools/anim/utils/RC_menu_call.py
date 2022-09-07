import inspect
import sys
import maya

filePath = inspect.getsourcefile(lambda:0)
clnName  = filePath.replace('\\', '/')
rc_Path = clnName.replace('/RC_menu_call.py', '')
sys.path.append(rc_Path)

from .RC_menu2 import rc_menuChange
from .RC_commands import rightClic_commands as rcc

def rightClicMenu(menu, obj):
    # RADIAL MENU
    itemLabel = ['Mirror Pose', 'Reverse Pose', 'switchIKFK', 'Reverse Sel', 'Mirror Sel']
    itemCmds  = ['rcc().mirrorReversePose("mirror")', 'rcc().mirrorReversePose("flip")', 'rcc().switchIKFK()', 'rcc().mirrorReverseSel("flip")', 'rcc().mirrorReverseSel("mirror")']
    itemPos   = ['NE', 'E', 'S', 'W', 'NW']

    for i in range(len(itemLabel)):
        command = lambda : itemCmds[i]
        cmds.menuItem(l=itemLabel[i], rp=itemPos[i], c=itemCmds[i], p=menu)  # c=itemCmds[i]

    # LIST MENU
    # object name
    ctrlName = obj.split(':')[-1]
    cmds.menuItem(label=ctrlName, boldFont=True, parent=menu)
    cmds.menuItem(divider=True, parent=menu)

    # Reset Attributs
    cmds.menuItem(label='Reset Attributs', c=lambda x: rcc().resetAttributs(), parent=menu)
    rcc().parentSwitch(menu)
    cmds.menuItem(divider=True, parent=menu)

    # Select All
    cmds.menuItem(label='Select All Controls', c=lambda x: rcc().selectAll(), parent=menu)
    
rc_menuChange()