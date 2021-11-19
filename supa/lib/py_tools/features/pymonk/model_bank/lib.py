import os.path
from smks_core.utils.python import logging_tools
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
            'guide': {
                'shape': 'nurbsSurface',
                'preset': 'Sphere',
            },
            'base_joint': {
                'transform': 'joint',
            },
            'skin_joint': {
                'transform': 'joint',
            },
            'controller': {
                'shape': 'nurbsCurve',
                'direction': [1, 0, 0],
                'preset': 'Circle',
            },
        }


instance = Lib()


def get(data):
    lib_dict = instance.__dict__
    LOGGER.debug('lib_dict: {}'.format(lib_dict))
    lib_data = lib_dict.get(data)
    LOGGER.debug('lib_data: {}'.format(lib_data))
    return copy.deepcopy(lib_data)


def get_limb_type(limb_type):
    return get('LIMB_TYPES').get(limb_type)


def get_item_dict(item_type):
    items_dict = get('ITEMS_DICT')
    if item_type not in items_dict:
        raise RuntimeError(
            "There is no definition of item_type '{}' in Lib.ITEMS_DICT"
            .format(item_type))
    return items_dict.get(item_type)


def register_limb_type(class_type, limb_type):
    instance.LIMB_TYPES.update({class_type: limb_type})
