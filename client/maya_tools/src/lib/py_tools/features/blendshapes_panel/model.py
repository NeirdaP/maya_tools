# from enum import IntEnum


# class Axis(IntEnum):
#     X = 0
#     Y = 1
#     Z = 2


class BlendshapesModel:
    def __init__(self):
        self._selected_mesh: str = ""
        # self._symmetry_axis: Axis = Axis.X
        self._symmetry_axis_name: str = "x"

    @property
    def selected_mesh(self) -> str:
        return self._selected_mesh

    @property
    def symmetry_axis_name(self) -> str:
        return self._symmetry_axis_name

    def set_selected_mesh(self, mesh: str):
        self._selected_mesh = mesh

    def set_symmetry_axis_name(self, axis_name: str):
        self._symmetry_axis_name = axis_name
