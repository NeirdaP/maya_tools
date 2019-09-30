from path import path

class projectScripts:
    def __init__(self):
        self.switchPath = path + '/animUI_window/projectScripts_lib/BDS/BDS_switchIKFK.py'
    def listParameters(self):
        return [self.nameButtonWidget(), self.nameButtonLabel(), self.buttonCommands(), self.buttonColors()]
    def nameButtonWidget(self):
        return ['animUI_BDS_source', 'animUI_BDS_mirrorPose', 'animUI_BDS_flipPose', 'animUI_BDS_switchIKFK']
    def nameButtonLabel(self):
        return ['BDS_source','BDS_mirPose', 'BDS_flipPose', 'BDS_switch']
    def buttonCommands(self):
        return ['execfile(\'' + self.switchPath + '\')', 'mel.eval("mirrorSel()")', 'mel.eval("reverseSel()")', 'eval(\'BDS_switchIKFK().switch()\')']
    def buttonColors(self):
        return [[0.4,0.4,0.4], [0.7,0.7,0.9], [0.6,0.6,0.9], [0.6,0.8,0.6]]