import maya.cmds as cmds

class animForLoc:
	def create_animForLoc(self, list_loc, size=1, partsParent=1):
		for obj in list_loc:
			parnt  = cmds.listRelatives(obj, p=True)[0]
			
			ns_parts	 = parnt.split(':')
			if not partsParent:
				ns_parts = obj.split(':')
			ns_obj	   = ':'.join(ns_parts[:-1])
			ns_shotSetup = 'ShotSetup'
			ns_toCreate  = ns_parts[-1]
			ns_anim	  = ':'.join([ns_obj, ns_shotSetup, ns_toCreate])
			name_anim1 = ns_anim + ':' + ns_parts[-1] + '_anim'
			name_anim2 = ns_anim + ':' + ns_parts[-1] + 'secondary_anim'

			if not cmds.objExists(name_anim1):
				bbox = cmds.exactWorldBoundingBox(obj)
				x = (bbox[0] + bbox[3]) / 2
				y = (bbox[1] + bbox[4]) / 2
				z = (bbox[2] + bbox[5]) / 2
				transR = cmds.xform(obj, q=True, ws=True, ro=True)

				if not cmds.namespace(ex=':'.join([ns_obj, ns_shotSetup])):
					cmds.namespace(add=ns_shotSetup, p=ns_obj)
				if not cmds.namespace(ex=ns_anim):
					cmds.namespace(add=ns_toCreate, p=(ns_obj + ':' + ns_shotSetup))

				cmds.select(cl=True)
				se = 1 * size
				anim1 = self.create_anim(name_anim1, se+2)
				anim2 = self.create_anim(name_anim2, se)
				cmds.parent(anim2, anim1)
				cmds.select(anim1, r=True)

				grp  = cmds.group(n=anim1 + '_null')
				cmds.xform(grp, ws=True, t=(x,y,z))
				cmds.xform(grp, ws=True, ro=(transR[0],transR[1],transR[2]))

				cmds.parentConstraint(anim2, obj, mo=True)
				cmds.scaleConstraint(anim2, obj, mo=True)
				cmds.parent(grp, parnt)
				cmds.select(anim1, r=True)

	def create_animLocForSel(self):
		sel = cmds.ls(sl=True)
		self.create_animForLoc(sel)

	def create_animLocFor_galionSalleDesMoteurs(self):
		self.create_animLocFor_pileA()
		self.create_animLocFor_fusibles()

	def create_animLocFor_pileA(self):
		all_pile = cmds.ls('OTHERS:galion_salle_des_moteurs:*:ForAnim:pile_a*', type='transform')
		all_loc = []
		for p in all_pile:
			loc = cmds.listRelatives(p, c=True, f=True)
			all_loc.append(loc[0])
		self.create_animForLoc(all_loc, size=5)

	def create_animLocFor_fusibles(self):
		all_loc = cmds.ls('OTHERS:galion_salle_des_moteurs:*:ForAnim:C_fusible*_loc', type='transform')
		loc_usual, loc_bucket = [], []
		for loc in all_loc:
			parnt  = cmds.listRelatives(loc, p=True)[0]
			if 'C_bol_a' in parnt:
				loc_bucket.append(loc)
			else:
				loc_usual.append(loc)
		self.create_animForLoc(loc_usual, size=2)
		self.create_animForLoc(loc_bucket, size=2, partsParent=0)

	def create_anim(self, name, se):
		anim = cmds.curve(n=name, d=1, p=([se,0,se], [-se,0,se], [-se,0,-se,], [se,0,-se], [se,0,se]))
		cmds.delete(anim, ch=True)
		shape = cmds.listRelatives(anim, s=True)[0]
		n_shp = anim + 'Shape'
		cmds.rename(shape, n_shp)
		cmds.setAttr(n_shp + '.overrideEnabled', 1)
		cmds.setAttr(n_shp + '.overrideColor', 14)
		return anim