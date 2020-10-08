'''

Written by Josh Sobel
joshsobel89@gmail.com
http://www.joshsobelrigs.com

Run with:

import js_animPolish.js_growShrink as js_growShrink
reload (js_growShrink)
js_growShrink.func()

'''



import maya.cmds as cmds
import maya.mel as mel
import sys



def run_sel (hideData = 1, smooth = 3):

	sel = cmds.ls (sl = 1, o = 1)
	verts = cmds.ls (sl = 1, fl = 1)
	cbs = cmds.channelBox ('mainChannelBox', q = 1, sma = 1)
	geos = []
	surfs = []
	worked = 0
	if sel:
		for i in sel:
			if cmds.nodeType (i) == 'transform':
				geos.append (i)
			elif cmds.nodeType (i) == 'mesh':
				surfs.append (i)

		for geo in geos:
			if cbs:
				for cb in cbs:
					if '.vtx[' in verts[0]:
						check = run (geo, cb = cb, verts = verts, smooth = smooth, hideData = hideData)
					else:
						check = run (geo, cb = cb, smooth = smooth, hideData = hideData)
					if check == 1:
						worked += 1
			else:
				if '.vtx[' in verts[0]:
					check = run (geo, verts = verts, smooth = smooth, hideData = hideData)
				else:
					check = run (geo, smooth = smooth, hideData = hideData)
				if check == 1:
					worked += 1

		for surf in surfs:
			geo = cmds.listRelatives (surf, p = 1, f = 1)[0]
			geos.append (geo)
			if cbs:
				for cb in cbs:
					if '.vtx[' in verts[0]:
						check = run (geo, cb = cb, verts = verts, smooth = smooth, hideData = hideData)
					else:
						check = run (geo, cb = cb, smooth = smooth, hideData = hideData)
					if check == 1:
						worked += 1
			else:
				if '.vtx[' in verts[0]:
					check = run (geo, verts = verts, smooth = smooth, hideData = hideData)
				else:
					check = run (geo, smooth = smooth, hideData = hideData)
				if check == 1:
					worked += 1

		cmds.select (geos)
		if worked >= 2:
			sys.stdout.write ("Created 'Grow/Shrink' on multiple objects.")
	else:
		cmds.warning ('Select some meshes!')



def run (geo, verts = [], cb = '', hideData = 1, smooth = 3):

	worked = 0

	# Check for existing
	attrs1 = cmds.listAttr (geo, k = 1)
	attrs = []
	for a in attrs1:
		if 'growShrink' in a:
			attrs.append (a)
	if attrs:
		num = len(attrs) + 1
	else:
		num = 1

	# Get isolated verts
	isoVerts = []
	for v in verts:
		if (v.split ('|')[-1]).startswith (geo.split ('|')[-1]):
			isoVerts.append (v)

	# Run fresh
	if not cb:

		# Duplicate and blend back
		dup = cmds.duplicate (geo, n = '{}_{}_LIVE'.format (geo,num), ic = 1, rr = 1)[0]
		if hideData == 1:
			cmds.setAttr ('{}.hiddenInOutliner'.format (dup), 1)
		for a in ['tx','ty','tz','rx','ry','rz','sx','sy','sz']:
			cmds.setAttr ('{}.{}'.format (dup,a), l = 0)
		par = cmds.listRelatives (dup, p = 1, f = 1)
		if par:
			cmds.parent (dup, w = 1)
		bs = cmds.blendShape (dup, geo, n = '{}_BS'.format (dup), o = 'world', w = [0,1])[0]

		# Add attribute control
		ln = 'growShrink_{}'.format (num)
		nn = 'Grow/Shrink {}'.format (num)
		cmds.addAttr (geo, at = 'float', dv = .1, k = 1, ln = ln, nn = nn)

		# Create polyMoveVertex
		pmv = cmds.polyMoveVertex (dup)[0]
		cmds.connectAttr ('{}.growShrink_{}'.format (geo,num), '{}.ltz'.format (pmv))

		# Flood verts
		if isoVerts:
			flood (isoVerts, bs, smooth = smooth)

		# Finalize
		cmds.setAttr ('{}.v'.format (dup), 0)
		cmds.select (geo)
		sys.stdout.write ("Created 'Grow/Shrink' on '{}'.".format (geo))
		worked = 1

	# Run on existing live duplicate from channel box selection
	else:

		if 'growShrink' in cb:

			oldNum = cb.split ('_')[-1]
			dup = '{}_{}_LIVE'.format (geo,oldNum)

			if cmds.objExists (dup):

				# Add attribute control
				ln = 'growShrink_{}'.format (num)
				nn = 'Grow/Shrink {}'.format (num)
				cmds.addAttr (geo, at = 'float', dv = .1, k = 1, ln = ln, nn = nn)

				# Create polyMoveVertex
				pmv = cmds.polyMoveVertex (dup)[0]
				cmds.connectAttr ('{}.growShrink_{}'.format (geo,num), '{}.ltz'.format (pmv))

				# Finalize
				cmds.select (geo)
				sys.stdout.write ("Created 'Grow/Shrink' on '{}'.".format (geo))
				worked = 1

			else:
				cmds.warning ("Couldn't find existing duplicate '{}'.".format (dup))

		else:
			cmds.warning ("Can only run on selected 'Grow/Shrink' channel box attributes. Otherwise, run with no channel box attributes selected.")

	return worked



def flood (verts, bs, smooth = 3):

	obj = str(verts[0]).split ('.')[0]
	cmds.hilite (obj, replace = 1)

	mel.eval ('ArtPaintBlendShapeWeightsTool')
	mel.eval ('artSetToolAndSelectAttr( "artAttrCtx", "blendShape.{}.baseWeights" );'.format (bs))
	cmds.select (verts)
	mel.eval ('artAttrPaintOperation artAttrCtx Replace;')
	mel.eval ('artAttrCtx -e -opacity 1 `currentCtx`;')
	mel.eval ('artAttrCtx -e -value 0 `currentCtx`;')
	cmds.select (verts)
	mel.eval ('invertSelection;')
	mel.eval ('artAttrCtx -e -clear `currentCtx`;')

	mel.eval ('artAttrPaintOperation artAttrCtx Smooth;')
	mel.eval ('artAttrCtx -e -opacity 1 `currentCtx`;')
	cmds.select ('{}.vtx[*]'.format (obj))
	for i in range (smooth):
		mel.eval ('artAttrCtx -e -clear `currentCtx`;')

	cmds.select (obj)
	mel.eval ('SelectTool;')