import os.path
import logging
import copy


class Lib(object):
    def __init__(self, *args, **kwargs):
        super(Lib, self).__init__(*args, **kwargs)

        # hard drive location where to save .json files
        self.SAVE_DIR = os.path.join(
            'E:',
            os.path.sep,
            'system',
            'profiles',
            'simonreynaud.SUPAMONKS',
            '_scripts',
            'files')

        self.LIMBS_FILE_SUFFIX = 'limbs.json'
        self.TEMPLATE_FILE_SUFFIX = 'tempalte.json'

        self.BUFFER_ITEM = 'am_buffer'
        self.GRAPH_CONFIG_ATTR = 'graph_config'
        self.HIERARCHY_CONFIG_ATTR = 'hierarchy_config'

        self.LIMB_TYPES = {}

        self.ITEMS_DICT = {
            'base_joint': {
                'transform': 'joint',
            },
            'skin_joint': {
                'transform': 'joint',
            },
            'controller': {
                'transform': 'transform',
                'shape': 'nurbsCurve',
                'direction': [1, 0, 0],
                'preset': 'Circle',
            },
        }


def get(data):
    lib_dict = Lib().__dict__
    logging.debug('lib_dict: {}'.format(lib_dict))
    lib_data = lib_dict.get(data)
    logging.debug('lib_data: {}'.format(lib_data))
    return copy.deepcopy(lib_data)
