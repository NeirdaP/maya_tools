import logging
import maya.cmds as mc
from . import guides
from supa.tools.lib.py_tools.rigging import lib

SPACE = ' ' * 4


class LimbBuilder(object):
    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #

    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self, limb):
        super(LimbBuilder, self).__init__()
        self._limb = limb

    @property
    def limb(self):
        return self._limb

    #  __   ___  __   __   __       ___  __   __   __
    # |  \ |__  /  ` /  \ |__)  /\   |  /  \ |__) /__`
    # |__/ |___ \__, \__/ |  \ /~~\  |  \__/ |  \ .__/
    #
    def undoable(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.debug(
                "Applying 'undoable' decorator to func: {}...".format(
                    func.__name__))
            mc.undoInfo(openChunk=True)
            try:
                func(*args, **kwargs)
            finally:
                mc.undoInfo(closeChunk=True)
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    #
    def _get_joint_name(self, iteration):
        name_parts = [self.limb.name, lib.TYPE_SUFFIXES.get('joint')]
        if self.limb.segments > 1:
            name_parts.insert(1, str(iteration + 1))
        return '_'.join(name_parts)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    @undoable
    def build(self):
        logging.info('Building self.char_instance: {}'.format(
            self.char_instance))
        logging.info('{}self.char_instance.name: {}'.format(
            SPACE, self.char_instance.name))

        self.build_skeleton()

    def base_joints(self, parent=None):
        """Build Limb joints and return a list of joints."""
        logging.info('self.limb: {}'.format(self.limb))
        joints = []
        mc.select(clear=True)
        if parent:
            mc.select(parent, replace=True)
        for i in range(self.limb.segments):
            joint = mc.joint(name=self._get_joint_name(i))
            joints.append(joint)

            # look for a guide
            if self.limb.guides:
                if len(self.limb.guides) >= i:
                    guide = self.limb.guides[i]
                    mc.xform(joint, ws=True, matrix=guide.matrix)
                else:
                    raise IndexError("No guide found for index: {}".format(i))
        logging.info('joints: {}'.format(joints))
        return joints
