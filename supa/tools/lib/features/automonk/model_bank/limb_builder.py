import logging
import maya.cmds as mc
from . import builder

SPACE = ' ' * 4


class LimbBuilder(object):
    def __init__(self, char_instance):
        super(LimbBuilder, self).__init__()
        self.char_instance = char_instance
        self.joints_dict = {}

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

    @undoable
    def build(self):
        logging.info('Building self.char_instance: {}'.format(
            self.char_instance))
        logging.info('{}self.char_instance.name: {}'.format(
            SPACE, self.char_instance.name))

        self.build_skeleton()

    def build_skeleton(self):
        """Build basic sekeleton."""
        root = self.char_instance.root
        logging.info('root: {}'.format(root))

        self.recursive_builder(root)

    def build_limb_skeleton(self, limb, parent=None):
        """Build Limb joints and return a list of joints."""
        logging.info('limb: {}'.format(limb))
        joints = []
        mc.select(clear=True)
        if parent:
            mc.select(parent, replace=True)
        for i in range(limb.segments):
            joint = mc.joint(name='_'.join([limb.name, str(i + 1), 'jnt']))
            joints.append(joint)
        logging.info('joints: {}'.format(joints))
        return joints

    def recursive_builder(self, limb, parent=None):
        """
        Build joints for given limb and all of its children and return a
        joints dict.
        """
        logging.info('{}Limb: {}'.format(SPACE * limb.depth, limb.name))
        limb_joints = self.build_limb_skeleton(limb, parent=parent)
        self.joints_dict[limb.name] = limb_joints
        children = limb.children
        logging.info('{}{} children'.format(SPACE * limb.depth, len(children)))
        for child in children:
            self.recursive_builder(child, parent=limb_joints[-1])
