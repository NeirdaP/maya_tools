import inspect
import sys

filePath = inspect.getsourcefile(lambda:0)
clnName  = filePath.replace('\\', '/')
fuistp_Path = clnName.replace('/FUI_setupCall.py', '')
sys.path.append(fuistp_Path)

try:
    dialog.deleteLater()
except:
    pass
dialog = show()