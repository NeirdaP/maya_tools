from smks_core.src.pipe.config import TaskType
from smks_core.src.pipe.directories import (get_typed_data_directory,
                                            init_directory)
from smks_core.src.pymonk.api.facades.pymonk_pipe_facade import (
    PymonkPipeFacade)
from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.features.pymonk.models.pymonk_pipe_model import (
    PymonkPipeModel)


class PymonkPipeController:
    def __init__(self, model):
        super().__init__()
        self._model: PymonkPipeModel = model
        self._pipe_facade = PymonkPipeFacade()

    # region Properties
    @property
    def task_name(self):
        return self._model.task_name
    # endregion

    # region Private Methods
    def _get_directory(self, data_type_name: str, asset_data_directory=None,
                       task_name=None):
        check_type(data_type_name, str, 'data_type_name')
        if task_name is None:
            task_name = self.task_name if self.task_name else TaskType.RIG
        typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                        task_name,
                                                        data_type_name)
        return init_directory(typed_data_directory)  # endregion
