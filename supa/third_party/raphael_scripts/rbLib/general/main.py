
import pymel.core as pm


class MainRigGroups(object):
    def __init__(self, name = 'rig'):

        super(MainRigGroups, self).__init__()
        
        self.createGroups(name)


    def createGroups(self, name):

    	self.mainGrp = pm.group(n = name + '_rig_grp', em = 1, w = 1)
    	self.jntGrp = pm.group(n = 'joint_grp', em = 1, p = self.mainGrp)
    	self.geoGrp = pm.group(n = 'geo_grp', em = 1, p = self.mainGrp)
    	

