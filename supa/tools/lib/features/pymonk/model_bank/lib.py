import os.path

# hard drive location where to save .json files
SAVE_DIR = os.path.join(
    'E:',
    os.path.sep,
    'system',
    'profiles',
    'simonreynaud.SUPAMONKS',
    '_scripts',
    'files')

LIMBS_FILE_SUFFIX = 'limbs.json'
TEMPLATE_FILE_SUFFIX = 'tempalte.json'

BUFFER_ITEM = 'am_buffer'
GRAPH_CONFIG_ATTR = 'graph_config'
HIERARCHY_CONFIG_ATTR = 'hierarchy_config'

LIMB_TYPES = {}

ITEMS_DICT = {
    'base_joint': {
        'transform': 'joint',
    },
    'skin_joint': {
        'transform': 'joint',
    },
    'controller': {
        'transform': 'transform',
        'shape': 'nurbs',
        'direction': [1, 0, 0],
        'preset': 'Circle',
    },
    'controller': {
        'transform': 'transform',
        'shape': 'nurbs',
    },
}
