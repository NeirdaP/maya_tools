from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCModel
from .builder import get_limb_loc
from .builder import list_root_locs
from .builder import list_limb_locs


class PymonkModel(AbstractMVCModel):

    def __init__(self):
        super(PymonkModel, self).__init__()
