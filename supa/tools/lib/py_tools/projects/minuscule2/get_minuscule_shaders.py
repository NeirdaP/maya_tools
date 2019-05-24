import pprint
import maya.cmds as cmds
import maya_shader_tools
import add_minuscule_shaders
import sys

debug = 0

hook_tools_path = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/SCRIPTS/python/hook_tools/'
supa.tools.lib.py_tools_path = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/SCRIPTS/python/supa.tools.lib.py_tools'

module_bank = supa.tools.lib.py_tools_path

if module_bank not in sys.path:
    print 'Updating sys.path with module_bank...'
    sys.path.append(module_bank)


    if debug:
        print 'sys.path:'
        pprint.pprint(sys.path)


maya_shader_tools.remove_all_shaders()
add_minuscule_shaders.add_minuscule_shaders()
