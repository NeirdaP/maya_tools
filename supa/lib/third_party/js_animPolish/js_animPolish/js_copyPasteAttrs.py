'''

Written by Josh Sobel
joshsobel89@gmail.com
http://www.joshsobelrigs.com

Select 1 vertex and run with:

import js_animPolish.js_copyPasteAttrs as js_copyPasteAttrs
reload (js_copyPasteAttrs)
js_copyPasteAttrs.func ()

'''



import maya.cmds as cmds
import maya.mel as mel
import sys
import js_animPolish as jsap
reload (jsap)



def copy (path = '', k = 0):

	sel = cmds.ls (sl = 1, l = 1)
	if sel:
		if len(sel) == 1:

			if path:
				if not path.endswith ('/'):
					root = '{}/'.format (path)
			else:
				root = jsap.__file__
				root = root.replace ('__init__.py', '')
			path = '{}user_copyPasteAttrs.py'.format (root)
			i = sel[0]
			
			f = open (path, 'w')
			f.write ("import maya.cmds as cmds\n\n")

			f.write ("sel = cmds.ls (sl = 1)\n")
			f.write ("if sel:\n")
			f.write ("    for i in sel:\n\n")
			if k == 1:
				attrs = cmds.listAttr (i, k = 1)
			elif k == 0:
				attrs = cmds.listAttr (i)
			for a in attrs:
				try:
					val = cmds.getAttr ('{}.{}'.format (i,a))
					f.write ("        try:\n")
					f.write ("            cmds.setAttr ('{}.{}'.format (i), {})\n".format ('{}',a,val))
					f.write ("        except:\n")
					f.write ("            pass\n\n")
				except:
					pass

			f.close ()
			sys.stdout.write ("Copied attributes to '{}'".format (path))

		else:
			cmds.warning ("Select 1 object!")
	else:
		cmds.warning ("Select 1 object!")



def paste (path = ''):
	
	sel = cmds.ls (sl = 1, l = 1)
	if sel:
		if path:
			if not path.endswith ('/'):
				root = '{}/'.format (path)
		else:
			root = jsap.__file__
			root = root.replace ('__init__.py', '')
		path = '{}user_copyPasteAttrs.py'.format (root)
		try:
			execfile (path)
		except:
			cmds.warning ("Couldn't find file...")
		sys.stdout.write ("Pasted attributes from '{}'".format (path))
	else:
		cmds.warning ("Select some objects!")