import inspect
import sys
import maya

filePath = inspect.getsourcefile(lambda:0)
clnName  = filePath.replace('\\', '/')
fui_Path = clnName.replace('/FUI_call.py', '')
sys.path.append(fui_Path)

from .facialUI_win import facialUI_dialog
facialUI_dialog().show(dockable = True)