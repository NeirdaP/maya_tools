import os
import json
import logging
import pprint
from supa.tools.lib.features.automonk import limbs
# reload(limbs)


class Char(object):

    def __init__(self, name):
        logger = self._init_logger('__init__')
        self.name = name
        self.root = None
        self.builder = None
        self._subscribers = []

        self.save_directory = os.path.join(
            'E:',
            os.path.sep,
            'system',
            'profiles',
            'simonreynaud.SUPAMONKS',
            '_scripts',
            'files')  # hard drive location where to save .json files

        # limbs file name format
        self.limbs_file_name = '{}_limbs.json'.format(self.name)
        # hard drive location to save limbs_file
        self.limbs_file_location = os.path.join(
            self.save_directory,
            self.limbs_file_name)

        # template file name format
        self.template_file_name = '{}_template.json'.format(self.name)
        # hard drive location to save template_file
        self.template_file_location = os.path.join(
            self.save_directory,
            self.template_file_name)

        self.char_namespace = ''
        self.template_namespace = ''
        self.setup_namespace = ''

        logger.debug(
            "\n#### Created new Char named: '{}' ####\n".format(self.name))

    def _init_logger(self, function_name):
        # Logger setup
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    def create_root(self):
        logger = self._init_logger('create_root')
        self.root = limbs.Root(self)
        self.builder = self.root.builder

        if self._subscribers:
            logger.debug(
                "Transferring any subscriber in self._subscribers to "
                "self.root...")
            for subscriber in self._subscribers:
                logger.debug(
                    "Transferring subscriber '{}'".format(subscriber))
                self.root.add_subscriber(subscriber)

            self.root.dispatch()

    def check_file_location(self, file_location):
        '''
        function that saves the limbs hierarchy in a json file
        '''
        save_file = 1
        if os.path.isfile(file_location):
            message = (
                "A file already exists at location:\n'{}'"
                "\nDo you want to override it?".format(file_location)
            )
            print message
            save_file = 0

            save_file = self.builder.file_override_dialog(message)

        return save_file


    def add_subscriber(self, subscriber):
        logger = self._init_logger('add_subscriber')
        logger.debug(
            "Checking if subscriber '{}' is not already declared to "
            "self._subscribers...".format(subscriber))
        if subscriber not in self._subscribers:
            logger.debug(
                "Adding subscriber '{}' to self._subscribers..."
                .format(subscriber))
            self._subscribers.append(subscriber)

        logger.debug("self._subscribers: {}".format(self._subscribers))

        if self._subscribers and self.root:
            for subscriber in self._subscribers:
                self.root.add_subscriber(subscriber)

    def save_limbs(self):
        '''
        function that saves the limbs hierarchy in a json file
        '''
        logger = self._init_logger('load_limbs')
        logger.debug('Start...')

        limbs_config = self.root.to_dict()
        file_location = self.limbs_file_location

        save_file = self.check_file_location(file_location)

        if save_file == 1:
            logger.debug(
                "Saving '{}' Limbs as json file at location: "
                "\n'{}'...\n".format(self.name, file_location)
            )
            with open(file_location, 'w') as fp:
                json.dump(limbs_config, fp, sort_keys=True, indent=4)

    def load_limbs(self):
        '''
        function that saves the limbs hierarchy in a json file
        '''
        logger = self._init_logger('load_limbs')

        file_location = self.limbs_file_location
        limbs_config = {}
        logger.debug(
            "Loading '{}' Char config from json file located at: "
            "\n'{}'...\n".format(self.name, file_location)
        )
        with open(file_location, 'r') as fp:
            limbs_config = json.load(fp)

        print "limbs_config after json loarding: {}".format(limbs_config)

        self.root.apply_dict(limbs_config)

    def set_to_char_namespace(self):
        logger = self._init_logger('set_to_char_namespace')
        logger.debug("Start...")
        self.builder.set_namespace(':')
        self.char_namespace = self.builder.add_new_namespace(self.name)
        self.builder.set_namespace(self.char_namespace)

    def create_guides(self):
        logger = self._init_logger('create_guides')
        logger.debug("Creating a template_namespace...")

        self.set_to_char_namespace()
        self.template_namespace = self.builder.add_new_namespace('template')
        logger.debug(
            "self.template_namespace: '{}'".format(self.template_namespace))
        self.builder.set_namespace(self.template_namespace)
        self.root.create_guides()
        self.builder.set_namespace(':')

    def create_graph(self):
        logger = self._init_logger('create_graph')
        logger.debug("Creating a graph...")
        self.root.create_graph()

    def delete_guides(self):
        self.builder.delete_namespace(self.template_namespace)

    def create_controllers(self):
        logger = self._init_logger('create_guides')
        logger.debug("Creating controllers...")
        self.root.create_controllers()

    def get_hierarchy_dict(self):
        logger = logging.getLogger('get_hierarchy_dict')
        logger.setLevel(logging.DEBUG)
        char_dict = {}
        hierarchy_dict = self.root.get_hierarchy_dict()
        logger.debug('hierarchy_dict:')
        pprint.pprint(hierarchy_dict)
        char_dict[self.name] = hierarchy_dict
        return char_dict

    def save_template(self):
        '''
        function that saves the template configuration in a json file
        '''
        logger = self._init_logger('save_template')
        logger.debug("Start...")

        template_config = self.root.get_hierarchy_dict()
        file_location = self.template_file_location

        save_file = self.check_file_location(file_location)

        if save_file == 1:
            logger.debug(
                "Saving Template '{}' as json file at location: "
                "\n'{}'...\n".format(self.name, file_location)
            )
            with open(file_location, 'w') as fp:
                json.dump(template_config, fp, sort_keys=True, indent=4)

    def load_template(self):
        '''
        function that loads the template configuration from a json file
        '''
        logger = self._init_logger('load_template')
        logger.debug("Start...")
        file_location = self.limbs_file_location
        template_config = {}
        logger.debug(
            "Loading '{}' Char config from json file located at: "
            "\n'{}'...\n".format(self.name, file_location)
        )
        with open(file_location, 'r') as fp:
            template_config = json.load(fp)

        print "template_config after json loarding: {}".format(template_config)

        self.root.apply_dict(template_config)

    def autorig_guides(self):
        logger = self._init_logger('autorig_guides')
        logger.debug("Start...")

        self.root.autorig_guides()
