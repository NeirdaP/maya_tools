import sys
import os

sys.path.append(os.path.dirname(__file__))

import maya.cmds as cmds


if cmds.window("GUI_Export_Shaders", exists=True):  # test de l'existence de la fenetre
    cmds.deleteUI("GUI_Export_Shaders")  # detruit la fenetre si elle existe
cmds.window("GUI_Export_Shaders", title="Supa Export / Import Shader", resizeToFitChildren=True, w=150, h=60)

# formLayout
formL = cmds.formLayout()
# tabLayout
tabL = cmds.tabLayout(innerMarginWidth=2, innerMarginHeight=2)
cmds.formLayout(formL, edit=True,
                attachForm=((tabL, 'top', 0), (tabL, 'left', 0), (tabL, 'bottom', 0), (tabL, 'right', 0)))

# columnLayout
exportColumnL = cmds.columnLayout(columnAttach=('both', 0), rowSpacing=10, columnWidth=300)
cmds.text(label='Select objects for which you want to export shaders.', align='left')
exportButton = cmds.button(label='Export', command='import export_shader as Sexport; Sexport.execute_export()')
cancelButton = cmds.button(label='Cancel', command='cmds.deleteUI("GUI_Export_Shaders")')
cmds.setParent('..')

# columnLayout
importColumnL = cmds.columnLayout(columnAttach=('both', 0), rowSpacing=10, columnWidth=300)
cmds.text(label='UP : Import shaders UP the pipeline\n(ex: SETUP to SHAD_RENDU)', align='left')
importButton1 = cmds.button(label='Import on all',
                            command='import import_shader as Simport;'
                                    'Simport._importDirection="UP" ;'
                                    'cmds.select(cl=True);'
                                    'Simport.execute_import();')
importButton2 = cmds.button(label='Import on selection',
                            command='import import_shader as Simport;'
                                    'Simport._importDirection="UP";'
                                    'Simport.execute_import()')
cmds.separator(height=10, width=150, style='double')
cmds.text(label='DOWN : Import shaders DOWN the pipeline\n(ex: SHAD_RENDU to SETUP)', align='left')
importButton1 = cmds.button(label='Import on all',
                            command='import import_shader as Simport;'
                                    'Simport._importDirection="DOWN";'
                                    'cmds.select(cl=True) ; Simport.execute_import()')
importButton2 = cmds.button(label='Import on selection',
                            command='import import_shader as Simport;'
                                    'Simport._importDirection="DOWN"; Simport.execute_import()')

cmds.setParent('..')

cmds.tabLayout(tabL, edit=True, tabLabel=((exportColumnL, 'Export Shader'), (importColumnL, 'Import Shader')))

cmds.showWindow()

