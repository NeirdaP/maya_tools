import os
import json
import logging
import pprint
from . import lib, limbs


class Char(object):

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

    # def create_graph(self):
    #     logging.debug("Creating a graph...")
    #     self.root.create_graph()

    def delete_guides(self):
        self.builder.delete_namespace(self.template_namespace)

    def create_controllers(self):
        logging.debug("Creating controllers...")
        self.root.create_controllers()

    @property
    def config(self):
        return {self.name: self.root.config}

    def set_config(self, char_config):
        input_type = type(char_config)
        if input_type is not dict:
            raise TypeError(
                "Please provide a valid char_config of type 'dict' "
                "(current input_type is: '{}')".format(input_type))
        for char_name, limbs_config in char_config.iteritems():
            self.root.set_config(limbs_config)

    # def save_template(self):
    #     """Save the template configuration in a json file."""
    #     template_config = self.root.config()
    #     file_location = self.template_file_location

    #     if self.check_file_location(file_location):
    #         logging.debug(
    #             "Saving Template '{}' as json file at location: "
    #             "\n'{}'...\n".format(self.name, file_location)
    #         )
    #         with open(file_location, 'w') as fp:
    #             json.dump(template_config, fp, sort_keys=True, indent=4)

    # def load_template(self):
    #     """Load the template configuration from a json file."""
    #     file_location = self.limbs_file_location
    #     template_config = {}
    #     logging.debug(
    #         "Loading '{}' Char config from json file located at: "
    #         "\n'{}'...\n".format(self.name, file_location)
    #     )
    #     with open(file_location, 'r') as fp:
    #         template_config = json.load(fp)

    #     print "template_config after json loarding: {}".format(template_config)

    #     self.root.apply_dict(template_config)

    def autorig_guides(self):
        self.root.autorig_guides()
