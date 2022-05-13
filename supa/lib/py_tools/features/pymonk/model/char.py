import os
from smks_core.logging import LOGGER
from . import builder
from .limbs import body_limbs, lib
from .char_config import CharConfig
from smks_core.rigging import model_loc
from . import limb_loc
import json


class Char(object):
    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self, name):
        self.name = name
        self._root = None
        self.builder = None
        self._model_loc = None
        self._dict_test = {}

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

        LOGGER.debug(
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

    @property
    def model_loc(self):
        return self._model_loc

    def _initialize(self):
        """
        Initialize by deleting self._root instance and creating a new one
        through the create_root method.
        """
        del(self._root)
        self.create_root()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    def create_root(self):
        """
        Cast a new instance of Root limb and assigned it to attribute
        self._root
        """
        self._root = body_limbs.Root(self)

    def create_limb_loc(self):

        self._dict_test[self.root.type] = self.get_root_children_dict(self.root)
        print "self._dict_test"
        print self._dict_test
        self._model_loc = model_loc.create_new_model_loc(self.name)
        self._model_loc.set_value('child_names', json.dumps(self._dict_test))

    def get_root_children_dict(self, root_children):
        current_dict ={}
        if root_children.children == []:
            return []
        else:
            for child in root_children.children:
                current_dict [child.type] = self.get_root_children_dict(child)
        return current_dict

    def set_config(self, char_config):
        if not isinstance(char_config, CharConfig):
            raise TypeError(
                "Expected a CharConfig input, got {}".format(
                    type(char_config)))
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
        LOGGER.debug('self.root: {}'.format(self.root))
        self.create_base_joints()
        self.create_controllers()

    @builder.undoable
    def create_guides(self):
        LOGGER.debug("Creating '{}' character guides...".format(self.name))
        self.root.create_guides()

    @builder.undoable
    def create_base_joints(self):
        """Build joints for given limb and all of its children."""
        LOGGER.debug("Creating {} base_joints...".format(self.name))
        self.root.create_base_joints()

    @builder.undoable
    def create_skin_joints(self):
        """Build joints for given limb and all of its children."""
        LOGGER.debug("Creating {} skin_joints...".format(self.name))
        self.root.create_skin_joints()

    @builder.undoable
    def create_controllers(self):
        """
        Build joints for given limb and all of its children and return a
        joints dict.
        """
        LOGGER.debug("Creating {} controllers...".format(self.name))
        self.root.create_controllers()

    @builder.undoable
    def build_rig(self):
        self.build_skeleton()
