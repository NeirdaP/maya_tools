__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"

import sys
from series.llc.maya.setup.rig_S3 import ReM_gui, ReM_tools
reload(ReM_gui)
reload(ReM_tools)

# to add in userSetup.py
def rld(*args):
    for x in sorted(sys.modules):
        if any([True for t in args if t in x]):
            del sys.modules[x]

#-----------------------------------------------------------
# SHELL
#-----------------------------------------------------------

debugMode = True

# switch directory
directory = 'D:/ReM_workspace/mayaScripts/ReM_liTools'
if debugMode:
    if directory not in sys.path:
        sys.path.insert(0, directory)
else:
    if directory in sys.path:
        sys.path.remove(directory)

ReM_toolBox_ui = ReM_gui.DockWidget(n = 'ReM_liTools', w=[ReM_tools.ToolBox()])

# delete ui
try:
    ReM_toolBox_ui.close()
    del ReM_toolBox_ui
except:
    pass

ReM_toolBox_ui.show()