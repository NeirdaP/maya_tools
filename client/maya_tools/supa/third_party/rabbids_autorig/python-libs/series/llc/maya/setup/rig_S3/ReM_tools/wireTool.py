__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core, ReM_gui, ReM_lib
import os
import maya.cmds as mc
from PySide2.QtWidgets import QMainWindow
from PySide2.QtCore import Qt


root = os.path.dirname(__file__).replace('\\', '/')
ui_file = os.path.join(root + '/', 'ui/wireTool.ui')
form_class, base_class = ReM_gui.load_ui(ui_file)


class WireTool(form_class, base_class):

    def __init__(self, parent=None):
        #
        # run ui
        self.parent = parent or ReM_gui.getMayaWindow()
        super(WireTool, self).__init__(self.parent)
        self.setupUi(self)
        if isinstance(self.parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        # connect buttons
        self.btn_mesh.clicked.connect(self.get_mesh)
        self.btn_curve.clicked.connect(self.get_curve)
        self.btn_makeWire.clicked.connect(self.createWire)

    def get_mesh(self):
        selection = mc.ls(sl=True)
        # check selection
        if len(selection) != 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select one mesh ...', c='yellow')
            return
        if ReM_lib.get_type(selection[0], shape=True) != 'mesh':
            ReM_gui.setLineInfo(self.line_info, 'Please, select one mesh ...', c='yellow')
            return
        # get mesh
        mesh = selection[0]
        self.txt_mesh.setText(mesh)
        self.txt_mesh.setStyleSheet('color: rgb(255, 255, 255);')
        ReM_gui.clear_lineInfo(self.line_info)
        mc.select(cl=True)
        return mesh

    def get_curve(self):
        selection = mc.ls(sl=True)
        # check selection
        if len(selection) != 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select one curve ...', c='yellow')
            return
        if ReM_lib.get_type(selection[0], shape=True) != 'nurbsCurve':
            ReM_gui.setLineInfo(self.line_info, 'Please, select one curve ...', c='yellow')
            return
        # get mesh
        curve = selection[0]
        self.txt_curve.setText(curve)
        self.txt_curve.setStyleSheet('color: rgb(255, 255, 255);')
        ReM_gui.clear_lineInfo(self.line_info)
        mc.select(cl=True)
        return curve

    @ReM_core.undoable
    def createWire(self):
        # curve selection
        curve = self.txt_curve.text()
        if not mc.objExists(curve):
            ReM_gui.setLineInfo(self.line_info, 'Please, select one curve ...', c='yellow')
            return
        # mesh selection
        mesh = self.txt_mesh.text()
        if not mc.objExists(mesh):
            ReM_gui.setLineInfo(self.line_info, 'Please, select one mesh ...', c='yellow')
            return
        # roots selection
        roots = mc.ls(sl=True, fl=True) or []
        if not roots:
            ReM_gui.setLineInfo(self.line_info, 'Please, select roots needed ...', c='yellow')
            return
        check = [i for i in roots if not mc.objectType(i, isType='transform') and not mc.objectType(i, isType='joint')]
        if check:
            ReM_gui.setLineInfo(self.line_info, 'Please, select only transform ...', c='yellow')
            return
        # get Window Value
        curveAttach = self.chk_attach.checkState()
        tangentConstraint = self.chk_tangent.checkState()
        # make wire
        ReM_lib.makeWire(curve, mesh, roots, ca=curveAttach, tang=tangentConstraint)
        # success info
        ReM_gui.setLineInfo(self.line_info, 'Wire added ...')


    # @ReM_core.undoable
    # def make_wire(self):
    #     """
    #     create a wire with a curve, a mesh and controls
    #     :return: nothing
    #     """
    #     #
    #     # curve selection
    #     curve = self.txt_curve.text()
    #     if not mc.objExists(curve):
    #         ReM_gui.setLineInfo(self.line_info, 'Please, select one curve ...', c='yellow')
    #         return
    #     skin = ReM_lib.get_connection(curve, 'skinCluster')
    #     petoc = ReM_lib.get_connection(curve, 'polyEdgeToCurve')
    #     rebuild = ReM_lib.get_connection(curve, 'rebuildCurve')
    #     cfsi = ReM_lib.get_connection(curve, 'curveFromSurfaceIso')
    #     curve_shape = ReM_lib.get_firstShape(curve)
    #     curve_shapeOrig = curve_shape + 'Orig'
    #     #
    #     # mesh selection
    #     mesh = self.txt_mesh.text()
    #     if not mc.objExists(mesh):
    #         ReM_gui.setLineInfo(self.line_info, 'Please, select one mesh ...', c='yellow')
    #         return
    #     #
    #     # get last deformer
    #     last_shape = ReM_lib.get_lastShape(mesh)
    #     last_deformer = mc.listConnections(last_shape + '.inMesh') or []
    #     if not last_deformer:
    #         ReM_gui.setLineInfo(self.line_info, 'Please, skin mesh before adding a wire ...', c='yellow')
    #         return
    #     last_deformer = last_deformer[0]
    #     deformed_geometries = mc.deformer(last_deformer, q=True, geometry=True) or []
    #     deformed_indexes = mc.deformer(last_deformer, q=True, geometryIndices=True) or []
    #     geometry_index = deformed_indexes[deformed_geometries.index(last_shape)]
    #     #
    #     # selection
    #     selection = mc.ls(sl=True)
    #     if not selection:
    #         ReM_gui.setLineInfo(self.line_info, 'Select all roots needed for the wire ...', c='yellow')
    #         return
    #     ctrls = [ReM_core.setName(sel, p='c', it=False) for sel in selection]
    #     joints = [ReM_core.setName(sel, p='sk', it=False) for sel in selection]
    #     #
    #     # get Window Value
    #     attach_state = self.chk_attach.checkState()
    #     tangent_state = self.chk_tangent.checkState()
    #     #
    #     # connect curve to controllers
    #     if self.rbtn_skin.isChecked():
    #         skin = mc.skinCluster(joints, curve, tsb=True, bm=0, sm=0, nw=1, wd=0)
    #     elif self.rbtn_cluster.isChecked():
    #         ReM_lib.create_cluster(ctrls)
    #         ReM_lib.autoWeightCurveOnClusters(curve, ctrls)
    #     #
    #     # add wire to mesh
    #     new_wire = ReM_core.setName(curve, p='wire')
    #     new_wire = \
    #         mel.eval(
    #             'wire -gw false -en 1 -ce 0 -li 0 -dds 0 10000 -n {0} -w {1} {2};'.format(new_wire, curve, mesh))[0]
    #     #
    #     # connect petoc if exist else connect shapeOrig
    #     if petoc:
    #         mc.connectAttr(
    #             last_deformer + '.outputGeometry[{0}]'.format(geometry_index), petoc + '.inputPolymesh', f=True)
    #         mc.connectAttr(petoc + '.outputcurve', new_wire + '.baseWire[0]', f=True)
    #         mc.delete(curve + 'BaseWire')
    #     else:
    #         mc.connectAttr(curve_shapeOrig + '.worldSpace[0]', new_wire + '.baseWire[0]', f=True)
    #         mc.delete(curve + 'BaseWire')
    #     #
    #     # loop in selection
    #     for sel in selection:
    #         pomi = ReM_core.setName(sel, p='pomi', ai='Tang')
    #         poci = ReM_core.setName(sel, p='poci')
    #         # curve attach
    #         if attach_state:
    #             ca = ReM_lib.curveAttach(curve, sel)[0]
    #             if petoc:
    #                 mc.connectAttr(petoc + '.outputcurve', poci + '.inputCurve', f=True)
    #             elif cfsi:
    #                 mc.connectAttr(cfsi + '.outputCurve', poci + '.inputCurve', f=True)
    #             elif skin:
    #                 mc.connectAttr(skin + '.outputGeometry[0]', poci + '.inputCurve', f=True)
    #         # tangent Constraint
    #         if tangent_state:
    #             # parent root to world
    #             mc.parent(sel, world=True)
    #             tangent = ReM_lib.tangentConstraint(mesh, curve, ca, [1, 0, 0], [0, 1, 0])[0]
    #             mc.connectAttr(last_deformer + '.outputGeometry[{0}]'.format(geometry_index), pomi + '.inMesh', f=True)
    #             if petoc:
    #                 mc.connectAttr(petoc + '.outputcurve', tangent + '.target[0].targetGeometry', f=True)
    #             elif skin:
    #                 mc.connectAttr(skin + '.outputGeometry[0]', tangent + '.target[0].targetGeometry', f=True)
    #             # parent root to ca
    #             mc.parent(sel, ca)
    #         # connect scale
    #         if attach_state:
    #             ReM_lib.connectScaleToSkinweight(mesh, sel, ca)
    #         mc.reorder(sel, r=1)
    #     # success info
    #     ReM_gui.setLineInfo(self.line_info, 'Wire added ...')