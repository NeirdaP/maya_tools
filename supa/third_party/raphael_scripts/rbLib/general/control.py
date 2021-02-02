'''
control in rbLib.rig

class to create controls
'''

import pymel.core as pm

from .. utils import transform

class Control(object):

    def __init__(self, name='new',
                ctrl_suffix='ctrl',
                offset_suffix='off',
                shape='circle'):

        super(Control, self).__init__()

        self.Ctrl = self.circle(name, radius = 1.0)
        self.Off = transform.add_offset_group(self.Ctrl)
        

        self._create_control()

    def circle(self, name='new', normal=(1, 0, 0), radius=1.0):

        ctrl = pm.circle(name=name, nr=normal, r=radius)

        return ctrl

    def _create_control(self):

        pass