import maya.cmds as cmds

class minus_cameraSwitch:

    def get_camNS(self):
        sel = cmds.ls(sl=True)
        if sel:
            obj = sel[-1]
            parts = obj.split(':')

            if parts[0] == 'CAMS' and parts[1] == 'CGCam':
                num = len(parts)
                return ':'.join(parts[0:num - 1]) + ':'
            elif len(parts) == 1:
                return ''
            else:
                return None
        else:
            return None


    def camera_switchParent(self):
        ns        = self.get_camNS()

        if not ns == None:
            main_anim = ns + 'craneMain_anim'
            cam       = ns + 'CAMERA'
            shp_anim  = cmds.listRelatives(main_anim, s=True)[0]
            state = cmds.getAttr(shp_anim + '.parentSwitch')
            val = 0
            cam1 = ns + 'CAMERA_setup'
            cam2 = ns + 'CAMERA_world'

            if state == 0:
                val = 1
                cam1 = ns + 'CAMERA_world'
                cam2 = ns + 'CAMERA_setup'
                
            transT = cmds.xform(cam1, q=True, ws=True, t=True)
            transR = cmds.xform(cam1, q=True, ws=True, ro=True)

            time = cmds.currentTime(q=True)
            cmds.setKeyframe([cam1, cam2], t=time - 1)
            cmds.setKeyframe(shp_anim, t=time - 1, at='parentSwitch')

            cmds.setAttr(shp_anim + '.parentSwitch', val)

            cmds.xform(cam2, ws=True, t=(transT[0], transT[1], transT[2]))
            cmds.xform(cam2, ws=True, ro=(transR[0], transR[1], transR[2]))

            cmds.setKeyframe([cam1, cam2], t=time)
            cmds.setKeyframe(shp_anim, t=time, at='parentSwitch')

            self.change_modelPanelCamera(cam1)
        
    def change_modelPanelCamera(self, cam):
        ns = self.get_camNS()
        if cam == ns + 'CAMERA_setup':
            switch_to = ns + 'CAMERA_world'
            cam = cam + 'Shape'
        else:
            switch_to = ns + 'CAMERA_setupShape'

        listPanel=[]
        for panelName in cmds.getPanel( type="modelPanel" ):
            if cmds.modelPanel( panelName,query=True, camera=True) == cam:
                listPanel.append( panelName )

        for pan in listPanel:
            cmds.modelPanel(pan, e=True, camera=switch_to)