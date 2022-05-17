import maya.cmds as cmds
from supa.lib.py_tools.features.auto_wire.builder import curve_from_edges
from supa.lib.py_tools.features.auto_wire.builder import curve_rebuild
from supa.lib.py_tools.features.auto_wire.builder import create_wire_bs
from supa.lib.py_tools.features.auto_wire.view import MyWidget


class Controller(object):
    #selected_edges = cmds.ls(sl=True)
    #print(selected_edges)

    def __init__(self):
        super(Controller, self).__init__()

    def msh_from_selected_edges(self, selected_edges):
        print('nul')
        #cmds.select(selected_edges[0].split()[:-1])

    def generate_curve_from_msh(self):
        curve_from_edges.generate_curve_from_msh(self._wire_name)

    def curve_rebuilder(self):
        curve_rebuild.curve_rebuild(self._wire_definition, self._wire_name)

    def create_wire_bs(self):
        pass
        #create_wire_bs.create_wire_bs(self._wire_name, self._msh_from_edges)

    def show_view(self):
        self.view = MyWidget(self)
        self.view.show()


    @property
    def _selected_edges(self):
        return cmds.ls(sl=True)

    @property
    def _wire_name(self):
        return self.view.wire_name

    @property
    def _wire_definition(self):
        return self.view.wire_definition

    @property
    def _msh_from_edges(self):
        return self.msh_from_selected_edges()
