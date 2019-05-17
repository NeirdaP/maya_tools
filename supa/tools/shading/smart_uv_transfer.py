from supa.tools import UITool, get_toolbox_for


class Modes(object):

    NO_PREFS = 'No Preferences'
    TOPO = 'By Topology'
    TOPO_ACCURATE = 'By Exact Topology'

    ALL = [NO_PREFS, TOPO, TOPO_ACCURATE]


class TransferTypes(object):

    COMPONENT = 'Component'
    WORLD = 'World'

    ALL = [COMPONENT, WORLD]


def mesh_hash(mesh):
    import maya.cmds as cmds
    mesh_data = cmds.polyEvaluate(mesh, edge=True, edgeComponent=True, face=True, faceComponent=True)
    # simple dictionary hashing, as suggested here:
    # https://stackoverflow.com/questions/5884066/hashing-a-dictionary
    if type(mesh_data) != dict:  # polyEvaluate failed
        return 0
    return hash(frozenset(mesh_data.items()))


class UVTransfer(UITool):

    WINDOW_NAME = "UV Transfer"

    def __init__(self, toolbox):
        super(UVTransfer, self).__init__(toolbox)
        self.source_obj_list = ""
        self.destination_obj_list = ""
        self.mapping = dict()
        self.mode_options = ""
        self.auto_mode_check = ""

        self.max_normal_comparison = ""
        self.threshold_error_field = ""

        self.transfer_options = ""
        self.clean_history_check = ""

    def icon(self):
        return "uv_transfer"

    def title(self):
        return "UV Transfer"

    def color(self):
        return 30, 125, 48

    def add_destination_object(self, *args):
        import maya.cmds as cmds

        #   reset destObj_textScrollList
        cmds.textScrollList(self.destination_obj_list, e=True, ra=True)
        self.mapping.clear()

        # base selection
        base_mshes = cmds.textScrollList(self.source_obj_list, q=True, ai=True)

        if not base_mshes:
            cmds.confirmDialog(title='Error', message='please, select a base object first', button=['Ok'],
                               cancelButton='Ok', dismissString='Ok')
            cmds.error('please, select a base object first')
            return

        meshes = []
        if not cmds.checkBox(self.auto_mode_check, q=True, value=True):
            meshes = cmds.ls(sl=True, l=True)
        else:
            meshes = cmds.ls(tr=True, l=True)

        meshes = meshes or []
        meshes = [mesh for mesh in meshes if mesh not in base_mshes]
        if not meshes:
            cmds.confirmDialog(title='Error', message='Please select destination objects which are not in sources list',
                               button=['Ok'], defaultButton='Ok')
            return

        max_normal_comparison = cmds.intSliderGrp(self.max_normal_comparison, q=True, v=True)
        threshold_error = cmds.floatFieldGrp(self.threshold_error_field, q=True, v1=True)

        mode = Modes.ALL[cmds.radioButtonGrp(self.mode_options, q=True, sl=True) - 1]
        if mode == Modes.NO_PREFS:
            for msh in cmds.ls(meshes, transforms=True):
                cmds.textScrollList(self.destination_obj_list, e=True, a=msh)
                self.mapping[msh] = base_mshes[0]
        elif mode == Modes.TOPO:
            source_evaluations = [mesh_hash(msh) for msh in base_mshes]
            for mesh in meshes:
                mesh_code = mesh_hash(mesh)
                for i, evaluation in enumerate(source_evaluations):
                    if mesh_code == evaluation:
                        cmds.textScrollList(self.destination_obj_list, e=True, a=mesh)
                        self.mapping[mesh] = base_mshes[i]
                        break
        elif mode == Modes.TOPO_ACCURATE:
            import re

            source_evaluations = [mesh_hash(msh) for msh in base_mshes]
            source_normals = []
            for msh in base_mshes:
                info = cmds.polyInfo(msh, faceNormals=True)[:max_normal_comparison]
                normal_sum = [0, 0, 0]
                for normal_info in info:
                    polyInfoArray = re.findall(r"[\d]+\.[\d]+", normal_info)
                    for i in range(len(normal_sum)):
                        normal_sum[i] += float(polyInfoArray[i])
                source_normals.append(normal_sum)

            cmds.polyInfo(cmds.ls(sl=True), faceNormals=True)
            for mesh in meshes:
                mesh_code = mesh_hash(mesh)
                for i, evaluation in enumerate(source_evaluations):
                    if mesh_code == evaluation:
                        info = cmds.polyInfo(mesh, faceNormals=True)[:max_normal_comparison]
                        normal_sum = [0, 0, 0]
                        for normal_info in info:
                            polyInfoArray = re.findall(r"[\d]+\.[\d]+", normal_info)
                            for j in range(len(normal_sum)):
                                normal_sum[j] += float(polyInfoArray[j])
                        for j, base_component in enumerate(source_normals[i]):
                            normal_sum[j] = abs(normal_sum[j] - base_component)
                        if pow(sum(normal_sum), 2) < threshold_error:
                            cmds.textScrollList(self.destination_obj_list, e=True, a=mesh)
                            self.mapping[mesh] = base_mshes[i]
                            break
        destinations = cmds.textScrollList(self.destination_obj_list, q=True, ai=True)
        if destinations:
            cmds.textScrollList(self.destination_obj_list, e=True,
                                si=cmds.textScrollList(self.destination_obj_list, q=True, ai=True))
            cmds.select(destinations)
        else:
            cmds.confirmDialog(title='Error', message='Cannot find any matching for these objects',
                               button=['Ok'], defaultButton='Ok')

    def add_source_object(self, *args):
        import maya.cmds as cmds

        selected = cmds.ls(sl=True, l=True)
        if len(selected) > 0:
            cmds.textScrollList(self.source_obj_list, e=True, ra=True)
            for object in selected:
                cmds.textScrollList(self.source_obj_list, e=True, a=object)
        else:
            cmds.confirmDialog(title='Error', message='please, select a mesh object', button=['Ok'], cancelButton='Ok',
                               dismissString='Ok')

    def select_destination_objects(self, *args):
        import maya.cmds as cmds

        cmds.select(cmds.textScrollList(self.destination_obj_list, q=True, si=True))

    def transfer(self, *args):
        import maya.cmds as cmds

        type = TransferTypes.ALL[cmds.radioButtonGrp(self.transfer_options, q=True, sl=True) - 1]

        uv_space = 0
        if type == TransferTypes.WORLD:
            uv_space = 4

        base_mshes = cmds.textScrollList(self.source_obj_list, q=True, ai=True)
        dest_mshes = cmds.textScrollList(self.destination_obj_list, q=True, si=True)

        if not base_mshes:
            cmds.confirmDialog(title='Error', message='Please define sources objects before',
                               button=['Ok'], defaultButton='Ok')
            return
        if not dest_mshes:
            cmds.confirmDialog(title='Error', message='Please define destination objects before',
                               button=['Ok'], defaultButton='Ok')
            return

        for mesh in dest_mshes:
            history = cmds.listHistory(mesh)
            found = False
            for node in history:
                if 'Orig' in node:
                    if cmds.listConnections(node) is not None:
                        cmds.setAttr(node + '.intermediateObject', 0)
                        cmds.transferAttributes(self.mapping[mesh], node, transferPositions=0, transferNormals=0,
                                                transferUVs=2, transferColors=2, sampleSpace=uv_space,
                                                sourceUvSpace='UVChannel_1', targetUvSpace='UVChannel_1',
                                                searchMethod=3, flipUVs=0, colorBorders=1)
                        cmds.delete(node, ch=True)
                        cmds.setAttr(node + '.intermediateObject', 1)
                        found = True
                        base = self.mapping[mesh]
                        del self.mapping[mesh]
                        self.mapping[node] = base

            if not found:
                cmds.transferAttributes(self.mapping[mesh], mesh, transferPositions=0, transferNormals=0, transferUVs=2,
                                        transferColors=2, sampleSpace=uv_space, sourceUvSpace='UVChannel_1',
                                        targetUvSpace='UVChannel_1', searchMethod=3, flipUVs=0, colorBorders=1)
                if cmds.checkBox(self.clean_history_check, q=True, value=True):
                    cmds.select(mesh)
                    cmds.DeleteHistory()
        cmds.confirmDialog(title='Success', message='The following transfer have been processed:\n - %s\n' %
                           '\n - '.join(["%s -> %s" % (key, value) for key, value in self.mapping.iteritems()]),
                           button=['Ok'], defaultButton='Ok')

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        super(UVTransfer, self).run(session, environment, context_oid)

        cmds.columnLayout(adj=True)

        cmds.columnLayout(adj=True)
        cmds.text(l='Base Object')

        self.source_obj_list = cmds.textScrollList(numberOfRows=2, allowMultiSelection=False, en=False)
        cmds.button(l='Add base Object', c=self.add_source_object)

        cmds.separator(h=30)

        cmds.text(l='Destination Object')

        self.destination_obj_list = cmds.textScrollList(numberOfRows=15, allowMultiSelection=True,
                                                        sc=self.select_destination_objects)

        self.mode_options = cmds.radioButtonGrp(label='Search Mode', labelArray3=Modes.ALL,
                                                numberOfRadioButtons=len(Modes.ALL), select=2)
        self.auto_mode_check = cmds.checkBox(label='Automatic (longer process)', value=True)

        cmds.frameLayout(cll=1, label='settings', borderStyle='etchedIn', cl=1)

        self.max_normal_comparison = cmds.intSliderGrp(l='Max Normals Comparison', v=100, minValue=10, maxValue=2000,
                                                       fieldMinValue=1, fieldMaxValue=10000, field=True)
        self.threshold_error_field = cmds.floatFieldGrp(l='Error Threshold', v1=0.1)

        cmds.setParent('..')
        cmds.button(l='Add Destination Objects', c=self.add_destination_object)
        cmds.separator(h=50)

        self.transfer_options = cmds.radioButtonGrp(label='Transfer Type', labelArray2=TransferTypes.ALL,
                                                    numberOfRadioButtons=len(TransferTypes.ALL), select=2)
        self.clean_history_check = cmds.checkBox(label='Clean History')

        cmds.button(l='Transfer UV', c=self.transfer)

        cmds.setParent('..')  # columnLayout

        cmds.showWindow()

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True)


UVTransfer(get_toolbox_for(__file__))
