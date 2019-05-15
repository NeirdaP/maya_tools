import os
import pprint
import pymel.core as pm
import maya.mel as mel


def get_dir_name():
	dirname = os.path.dirname(os.path.realpath('__file__'))
	return dirname

get_work_path = 0
if get_work_path:
	print 'dir_name: %s'  % get_dir_name()

def srPrint(blocIndent, stringChain):
	textIndent = ''
	for i in range(0, blocIndent):
		textIndent += '    '
	print textIndent+stringChain


debug = 0

if debug:
	print '\n__________________________________________\namBuildMenu.py\n------------------------------------------\n'



#----------------------------------------------------------------------------------------------------------- Get Maya Main Window Name
# Name of the global variable for the Maya window
if debug:
	print 'Detecting Main Maya window...'
MainMayaWindow = pm.language.melGlobals['gMainWindow']
if debug:
	print 'MainMayaWindow: '+MainMayaWindow+'\n'
#-----------------------------------------------------------------------------------------------------------

#----------------------------------------------------------------------------------------------------------- Create amMenu
if debug:
	srPrint(0, "Creating amMenu...")
amMenu = 'amMenu'
if debug:
	srPrint(0,'Checking for existing '+amMenu+'...\n')
# Build a menu and parent under the Maya Window
if pm.menu(amMenu, q=True, exists=True):
	if debug:
		srPrint(2,'amMenu already exists. Deleting it...')
	pm.menu(amMenu, e=True, dai=True)
	pm.deleteUI(amMenu, menu=True)
	if debug:
		srPrint(2,'amMenu deleted')
if debug:
	srPrint(1, "amMenu doesn't exist yet. Creating it...")

amMenu = pm.menu(amMenu, parent=MainMayaWindow, to=True)
#----------------------------------------------------------------------------------------------------------- Read path to get content of amMenu



import maya.mel as mel
path = mel.eval('amPath()')
print 'path: '+path
if path == '':
	path = "E:/system/profiles/simonreynaud.SUPAMONKS/_scripts/automonk/mel/am/"

uiPath = path+"ui/"
print uiPath

if debug:
	print "Reading path: "+uiPath+"...\n"

rootDict = {}
foldersDict = {}
filesDict = {}
for root, folders, files in os.walk(uiPath):
	rootname = os.path.basename(root)
	
	fullpath = uiPath+rootname
	if rootname != '':
		fullpath += '/'

	if debug:
		print 'fullpath: '+fullpath

	if rootname == '':
		parentMenu = amMenu
	else:
		parentMenu = rootname
	
	folders.sort()
	for folder in folders: 
		foldersDict[folder] = rootname
		folderMenuItem = pm.menuItem(folder, label=folder, parent=parentMenu, sm=True, to=True)
		if debug:
			srPrint(2, 'folderMenuItem: '+folderMenuItem)


	files.sort()
	for file in files:
		filesDict[file] = rootname

		filepath = '"'+fullpath+file+'"'
		command = "mel.eval( 'source "+filepath+"')"

		if debug:
			print 'command: '+command

		item_label = file[:-4]						# Remove the last 4 characters of the string ('.mel')
		item_label = item_label.replace('_', ' ')	# replace underscores ('_') by spaces (' ')

		fileMenuItem = pm.menuItem(file, label=item_label, parent=parentMenu, sm=False, command=command)
		if debug:
			srPrint(2, 'fileMenuItem: '+fileMenuItem)