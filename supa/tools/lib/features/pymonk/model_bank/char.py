import os
import logging
from . import builder, lib, limbs

SPACE = ' ' * 4


class Char(object):
    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self, name):
        self.name = name
        self._root = None
        self.builder = None

        # hard drive location to save character files
        # limbs file name format
        self.limbs_file_location = os.path.join(
            lib.get('SAVE_DIR'), '_'.join(
                [self.name, lib.get('LIMBS_FILE_SUFFIX')]))

        # template file name format
        self.template_file_location = os.path.join(
            lib.get('SAVE_DIR'), '_'.join(
                [self.name, lib.get('TEMPLATE_FILE_SUFFIX')]))

        self.char_namespace = ''
        self.template_namespace = ''
        self.setup_namespace = ''

        logging.debug(
            "\n#### Created new Char named: '{}' ####\n".format(self.name))

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def root(self):
        return self._root

    @property
    def config(self):
        return {self.name: self.root.config}

    def _initialize(self):
        del(self._root)
        self.create_root()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    def create_root(self):
        self._root = limbs.Root(self)

    def set_config(self, char_config):
        input_type = type(char_config)
        if input_type is not dict:
            raise TypeError(
                "Please provide a valid char_config of type 'dict' "
                "(current input_type is: '{}')".format(input_type))
        for char_name, limbs_config in char_config.iteritems():
            self._initialize()
            self.root.set_config(limbs_config)

    def set_limbs_2d_positions(self, *args, **kwargs):
        self.root.set_limbs_2d_positions(*args, **kwargs)

    def set_limbs_3d_positions(self, *args, **kwargs):
        self.root.set_limbs_3d_positions(*args, **kwargs)

    def set_limbs_2d_size(self, *args, **kwargs):
        self.root.set_limbs_2d_size(*args, **kwargs)

    def autorig_guides(self):
        self.root.autorig_guides()

    def build_skeleton(self):
        """Build basic sekeleton."""
        logging.debug('self.root: {}'.format(self.root))
        self.create_base_joints()
        self.create_controllers()

    @builder.undoable
    def create_guides(self):
        logging.debug("Creating '{}' character guides...".format(self.name))
        self.root.create_guides()

    @builder.undoable
    def create_base_joints(self):
        """Build joints for given limb and all of its children."""
        logging.debug("Creating {} base_joints...".format(self.name))
        self.root.create_base_joints()

    @builder.undoable
    def create_skin_joints(self):
        """Build joints for given limb and all of its children."""
        logging.debug("Creating {} skin_joints...".format(self.name))
        self.root.create_skin_joints()

    @builder.undoable
    def create_controllers(self):
        """
        Build joints for given limb and all of its children and return a
        joints dict.
        """
        logging.debug("Creating {} controllers...".format(self.name))
        self.root.create_controllers()

    @builder.undoable
    def build_rig(self):
        self.build_skeleton()
