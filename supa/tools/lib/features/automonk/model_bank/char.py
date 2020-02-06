import os
import json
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
        self.root = None
        self.builder = None
        self._subscribers = []

        # hard drive location to save character files
        # limbs file name format
        self.limbs_file_location = os.path.join(
            lib.SAVE_DIR, '_'.join([self.name, lib.LIMBS_FILE_SUFFIX]))

        # template file name format
        self.template_file_location = os.path.join(
            lib.SAVE_DIR, '_'.join([self.name, lib.TEMPLATE_FILE_SUFFIX]))

        self.char_namespace = ''
        self.template_namespace = ''
        self.setup_namespace = ''

        logging.debug(
            "\n#### Created new Char named: '{}' ####\n".format(self.name))

    @property
    def config(self):
        return {self.name: self.root.config}

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #

    def create_root(self):
        self.root = limbs.Root(self)
        # self.builder = self.root.builder

        if self._subscribers:
            logging.debug(
                "Transferring any subscriber in self._subscribers to "
                "self.root...")
            for subscriber in self._subscribers:
                logging.debug(
                    "Transferring subscriber '{}'".format(subscriber))
                self.root.add_subscriber(subscriber)

            self.root.dispatch()

    def init(self):
        del(self.root)
        self.create_root()

    def check_file_location(self, file_location):
        """function that saves the limbs hierarchy in a json file."""
        if not os.path.isfile(file_location):
            return True
        message = (
            "A file already exists at location:\n'{}'"
            "\nDo you want to override it?".format(file_location)
        )
        logging.info(message)

        return self.builder.file_override_dialog(message)

    def add_subscriber(self, subscriber):
        logging.debug(
            "Checking if subscriber '{}' is not already declared to "
            "self._subscribers...".format(subscriber))
        if subscriber not in self._subscribers:
            logging.debug(
                "Adding subscriber '{}' to self._subscribers..."
                .format(subscriber))
            self._subscribers.append(subscriber)

        logging.debug("self._subscribers: {}".format(self._subscribers))

        if self._subscribers and self.root:
            for subscriber in self._subscribers:
                self.root.add_subscriber(subscriber)

    def save_limbs(self):
        """Saves the limbs hierarchy in a json file."""
        limbs_config = self.root.to_dict()
        file_location = self.limbs_file_location

        save_file = self.check_file_location(file_location)

        if save_file == 1:
            logging.debug(
                "Saving '{}' Limbs as json file at location: "
                "\n'{}'...\n".format(self.name, file_location)
            )
            with open(file_location, 'w') as fp:
                json.dump(limbs_config, fp, sort_keys=True, indent=4)

    def load_limbs(self):
        """Load the limbs hierarchy from a json file."""
        file_location = self.limbs_file_location
        limbs_config = {}
        logging.debug(
            "Loading '{}' Char config from json file located at: "
            "\n'{}'...\n".format(self.name, file_location)
        )
        with open(file_location, 'r') as fp:
            limbs_config = json.load(fp)

        print "limbs_config after json loarding: {}".format(limbs_config)

        self.root.apply_dict(limbs_config)

    def set_to_char_namespace(self):
        self.builder.set_namespace(':')
        self.char_namespace = self.builder.add_new_namespace(self.name)
        self.builder.set_namespace(self.char_namespace)

    def create_guides(self):
        logging.debug("Creating a template_namespace...")

        self.set_to_char_namespace()
        self.template_namespace = self.builder.add_new_namespace('template')
        logging.debug(
            "self.template_namespace: '{}'".format(self.template_namespace))
        self.builder.set_namespace(self.template_namespace)
        self.root.create_guides()
        self.builder.set_namespace(':')

    def delete_guides(self):
        self.builder.delete_namespace(self.template_namespace)

    def create_base_joints(self):
        """
        Build joints for given limb and all of its children and return a
        joints dict.
        """
        logging.debug("Creating {} base_joints...".format(self.name))
        self.root.create_base_joints()

    def create_controllers(self):
        """
        Build joints for given limb and all of its children and return a
        joints dict.
        """
        logging.debug("Creating {} controllers...".format(self.name))
        self.root.create_controllers()

    def set_config(self, char_config):
        input_type = type(char_config)
        if input_type is not dict:
            raise TypeError(
                "Please provide a valid char_config of type 'dict' "
                "(current input_type is: '{}')".format(input_type))
        for char_name, limbs_config in char_config.iteritems():
            self.init()
            self.root.set_config(limbs_config)

    def autorig_guides(self):
        self.root.autorig_guides()

    # def create_base_joints(self, limb, parent=None):
    #     logging.info('{}Limb: {}'.format(SPACE * limb.depth, limb.name))
    #     limb.create_base_joints(parent=parent)
    #     logging.info('{}{} limb.children'.format(
    #         SPACE * limb.depth, len(limb.children)))
    #     for child in limb.children:
    #         self.create_base_joints(child, parent=limb.base_joints[-1])

    # def create_controllers(self, limb, parent=None):
    #     logging.info('{}Limb: {}'.format(SPACE * limb.depth, limb.name))
    #     limb.create_base_joints(parent=parent)
    #     logging.info('{}{} limb.children'.format(
    #         SPACE * limb.depth, len(limb.children)))
    #     for child in limb.children:
    #         self.create_controllers(child, parent=limb.base_joints[-1])

    def build_skeleton(self):
        """Build basic sekeleton."""
        logging.info('self.root: {}'.format(self.root))
        self.create_base_joints()
        self.create_controllers()

    @builder.undoable
    def build_rig(self):
        self.build_skeleton()
