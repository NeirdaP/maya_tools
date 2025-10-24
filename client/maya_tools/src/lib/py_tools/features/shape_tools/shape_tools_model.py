from typing import Dict, List, Any

from smks_core.src.smks_utils.python.object_types import check_type


class ShapeToolsModel:
    def __init__(self):
        self._curve_script = None

    @property
    def curve_script(self) -> Dict[str, List[Dict[str, Any]]]:
        return self._curve_script

    def set_curve_script(self, curve_script: Dict[str, List[Dict[str, Any]]]):
        check_type(curve_script, dict, 'dict_list')
        # print_dict(dict_list, 'dict_list')
        curve_names = list(curve_script.keys())
        shape_dict_lists = list(curve_script.values())
        check_type(curve_names[0], str, 'curve_names[0]')
        check_type(shape_dict_lists[0], list, 'shape_dict_lists[0]')
        self._curve_script = curve_script
