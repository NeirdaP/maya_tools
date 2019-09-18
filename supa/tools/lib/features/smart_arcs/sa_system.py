"""Smart Arcs Model."""
import logging

class SmartArcsSystem(object):
    """Smart Arc System."""

    def __init__(self):
        """Constructor."""
        super(SmartArcsSystem, self).__init__()

        self.sides = 'lr'
        self.base_name = 'smart_arc_system#'
        self.radius = 1.0
        self.joint_radius = 1.0
        self.center_loc = None
        self.system_instance = None
        self.ctrl_lines = []
        self.arcs = []
        self.arc_nodes = []
        self.joints = []

    def set_base_name(self, base_name):
        """Set New Base Name."""
        if base_name:
            self.base_name = base_name

    def get_joints(self):
        """Get Joints."""
        for joint in self.joints:
            logging.info(joint)
        return self.joints


    def get_config(self):
        """Get Configuration dict."""
        config = {}
        for key, value in self.__dict__.iteritems():
            logging.info(
                'storing self.__dict__ key {} and value {}...'.format(
                    key, value))
            config[key] = value
        return config

    def set_config(self, config):
        """Set Configuration dict."""
        for key, value in config.iteritems():
            logging.info(
                'setting self.__dict__ key {} to value {}...'.format(
                    key, value))
            self.__dict__[key] = value
