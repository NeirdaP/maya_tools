import os
import pprint
import pymel.core as pm
import maya.mel as mel
import sys

suparig_path = os.path.join('E:', os.path.sep, 'system', 'profiles', 'simonreynaud.SUPAMONKS', '_scripts', 'suparig')

if suparig_path not in sys.path:
	sys.path.append(suparig_path)

import supa.lib.py_tools.debug_lib as dg


def get_dir_name():
	dir_name = os.path.dirname(os.path.realpath(__file__))
	return dir_name


get_work_path = 0
if get_work_path:
	LOGGER.info(1, debug, 'dir_name: %s'  % get_dir_name() )



def srPrint(blocIndent, stringChain):
	textIndent = ''
	for i in range(0, blocIndent):
		textIndent += '    '
	LOGGER.info(1, debug, textIndent+stringChain)


debug = 1

LOGGER.info(0, debug, '\n__________________________________________\namBuildMenu.py\n------------------------------------------\n')



#----------------------------------------------------------------------------------------------------------- Get Maya Main Window Name
# Name of the global variable for the Maya window
LOGGER.info(0, debug, 'Detecting Main Maya window...')
MainMayaWindow = pm.language.melGlobals['gMainWindow']
LOGGER.info(0, debug, 'MainMayaWindow: '+MainMayaWindow+'\n')
#-----------------------------------------------------------------------------------------------------------

#----------------------------------------------------------------------------------------------------------- Create amMenu
LOGGER.info(0, debug, "Creating amMenu...")
amMenu = 'amMenu'

LOGGER.info(0, debug, 'Checking for existing '+amMenu+'...\n')
# Build a menu and parent under the Maya Window
if pm.menu(amMenu, q=True, exists=True):
	LOGGER.info(1, debug, 'amMenu already exists. Deleting it...')

	pm.menu(amMenu, e=True, dai=True)
	pm.deleteUI(amMenu, menu=True)

	LOGGER.info(1, debug, 'amMenu deleted')

LOGGER.info(0, debug, "amMenu doesn't exist yet. Creating it...")

amMenu = pm.menu(amMenu, parent=MainMayaWindow, to=True)
#----------------------------------------------------------------------------------------------------------- Read path to get content of amMenu



path = mel.eval('amPath()')
LOGGER.info(0, debug, 'path: %s' % path)
if path == '':
	# path = "E:/system/profiles/simonreynaud.SUPAMONKS/_scripts/automonk/mel/am/"
	path = os.path.join('E:', os.path.sep, 'system', 'profiles', 'simonreynaud.SUPAMONKS', '_scripts', 'suparig', 'mel', 'am')

uiPath = os.path.join(path, 'ui')
LOGGER.info(0, debug, 'uiPath: %s' % uiPath)


LOGGER.info(0, debug, "Reading path: "+uiPath+"...\n")

rootDict = {}
foldersDict = {}
filesDict = {}

for root, folders, files in os.walk(uiPath):
	rootname = os.path.basename(root)
	LOGGER.info(1, debug, 'rootname: %s' % rootname)


	# if rootname != '':
	# 	fullpath += '/'
	# fullpath = uiPath
	# if rootname != 'ui':
	# 	fullpath = os.path.join(uiPath, rootname)

	fullpath = os.path.join(uiPath, rootname)

	LOGGER.info(1, debug, 'fullpath: '+fullpath)

	if rootname == 'ui':
		parentMenu = amMenu
	else:
		parentMenu = rootname

	LOGGER.info(1, debug, 'parentMenu: '+parentMenu)

	folders.sort()
	for folder in folders:
		foldersDict[folder] = rootname
		print('Adding menuItem(%s, label=%s, parent=%s, sm=True, to=True)...' % (folder, folder, parentMenu))
		folderMenuItem = pm.menuItem(folder, label=folder, parent=parentMenu, sm=True, to=True)
		LOGGER.info(2, debug, 'folderMenuItem: '+folderMenuItem)


	files.sort()
	for file in files:
		filesDict[file] = rootname

		file_path = '"%s"' % os.path.join(fullpath, file)
		LOGGER.info(2, debug, 'file_path: %s' % file_path)

		maya_file_path = file_path.replace('\\', '/')				# replacing \ by /
		LOGGER.info(2, debug, 'maya_file_path: %s' % maya_file_path)

		command = "mel.eval( 'source %s')" % maya_file_path

		LOGGER.info(2, debug, 'command: '+command)

		item_label = file[:-4]						# Remove the last 4 characters of the string ('.mel')
		item_label = item_label.replace('_', ' ')	# replace underscores ('_') by spaces (' ')

		fileMenuItem = pm.menuItem(file, label=item_label, parent=parentMenu, sm=False, command=command)
		LOGGER.info(2, debug, 'fileMenuItem: '+fileMenuItem)