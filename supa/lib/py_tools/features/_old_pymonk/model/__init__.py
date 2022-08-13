import os
from ._abstract_model import Model
from smks_core.logging import LOGGER
from maya_tools.supa.lib.py_tools.features.pymonk.model import builder
from . import char
from .limbs import abstract_limbs
from .limbs import lib
from . import limbs
from .char_config import CharConfig
from .presets import PRESETS
from .presets import PRESETS_LIST


SAVE_DIR = os.path.join(
    'E:',
    os.path.sep,
    'system',
    'profiles',
    'simonreynaud.SUPAMONKS',
    '_scripts',
    'files')
