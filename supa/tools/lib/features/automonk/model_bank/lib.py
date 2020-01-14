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

HIERARCHY_PRESETS = ('biped', 'quadruped', 'insect', 'arachnid')