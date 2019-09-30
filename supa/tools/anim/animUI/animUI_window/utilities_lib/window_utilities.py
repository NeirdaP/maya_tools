## MAYA UTILITIES FOR WINDOWS
import glob, os

from ...path import path

import maya.cmds as cmds

class procedural_commands():
	def popUpMenu_creation(self, *args):
		## Args => 0:popupName, 1:parentMenu
		pop        = args[0] + '_pop'
		cmds.popupMenu(pop, p=args[1])

	def menuItem_creation(self, *args):
		## Args => 0:nameLabel, 1:command
		cmds.menuItem(l=args[0], c=args[1])

	def button_creation(self, *args):
		## Args => 0:nameWidget, 1:nameLabel, 3:parent, 4:valueW, 5:valueH
		cmds.button(args[0], l=args[1], p=args[2], w=args[3], h=args[4])

		if len(args) > 5:
			cmds.button(args[0], e=True, c=args[-1])

	def iconTextButton_creation(self, *args):
		## Args => 0:nameWidget, 1:picFile, 2:nameLabel, 3:style, 4:parent, 5:annotation, 6:valueW, 7:valueH, 8:command/if wanted
		cmds.iconTextButton(args[0], l=args[2], st=args[3], p=args[4], ann=args[5], w=args[6], h=args[7])

		if args[1] != '':
			cmds.iconTextButton(args[0], e=True, image1=args[1])
		if len(args) > 8:
			cmds.iconTextButton(args[0], e=True, c=args[-1])

	def formLayoutEdit(self, *args):
		## Args => 0:mode, 1:formL, 2:widget, 3:side, 4:offset, 5:widget parent
		if args[0] == 'af':
			cmds.formLayout(args[1], e=True, af=(args[2], args[3], args[4]))
		elif args[0] == 'ac':
			cmds.formLayout(args[1], e=True, ac=(args[2], args[3], args[4], args[5]))
		elif args[0] == 'ap':
			cmds.formLayout(args[1], e=True, ap=(args[2], args[3], args[4], args[5]))

	def formLayoutMultiEdit(self, *args):
		## Args => 0:list mode, 1:formL, 2:widget, 3:list side, 4:list offset, 5:list widget parent/optionnal
		# Only give 1 layout and 1 widget
		# All len(lists) must be the same
		for i in range(len(args[0])):
			self.formLayoutEdit((args[0])[i], args[1], args[2], (args[3])[i], (args[4])[i], (args[5])[i])

	## MARKING MENU
	def createMM(self, menuMM, parentLayout, parameters):
		procedural_commands().popUpMenu_creation(menuMM, parentLayout)
		cmds.popupMenu((menuMM + '_pop'), e=True, mm=True, button=parameters[0])
		itemLabel = parameters[1]
		itemCmds  = parameters[2]
		itemPos   = parameters[3]

		for i in range(len(itemLabel)):
			cmds.menuItem(l=itemLabel[i], c=itemCmds[i], rp=itemPos[i], p=(menuMM + '_pop'))

	## GET SCENE NAME
	def getSNparts(self):
		scenePath = cmds.file(q=True, sn=True)
		parts     = scenePath.split('/')
		return parts

	## GET PROJECT
	def getProject(self):
		project = self.getSNparts()[2]
		return project

	def getProjectFolder(self):
		os.chdir(path + '/animUI_window/projectScripts_lib')
		allFiles = []

		for folder in os.listdir("."):
			if os.path.isdir(folder):
				allFiles.append(folder)
		return allFiles

	def getAllProjects(self):
		folders  = self.getProjectFolder()
		projects = []
		for f in folders:
			projects.append(f)
		return projects