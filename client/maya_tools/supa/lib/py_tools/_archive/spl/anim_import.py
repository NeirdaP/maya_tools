import maya.cmds as cmds
from maya_tools.supa.lib.py_tools.cgirard_utilities import general_utilities
from maya_tools.supa.lib.py_tools.cgirard_utilities import maya_utilities
from maya_tools.supa.lib.py_tools.spl import anim_IE_utilities

# import os
# import sys

# def import_commands():
#     this_path = os.path.dirname(__file__)
#     path      = this_path.replace(
#         'utilities_lib\\commands_utilities\\anim_importExport', '')
#     if not path in sys.path:
#         sys.path.append(path)
# import_commands()

# import utilities_lib.general_utilities.general_utilities as general_utilities
# import utilities_lib.maya_utilities.maya_utilities       as maya_utilities
# import anim_IE_utilities

# reload(general_utilities)
# reload(maya_utilities)
# reload(anim_IE_utilities)

gut = general_utilities.general_utilities()
mut = maya_utilities.maya_utilities()
ie_ut = anim_IE_utilities.anim_IE_utilities()


class anim_import:
    def __init__(self, *args):
        self.fileName = args[0]

        # NAME
        self.specAnim = 'anim'
        self.specCached = 'cached'
        self.specStatic = 'static'
        self.specConstraint = 'constraint'
        self.specKeys = 'keys'

    def get_nameAnimSaved(self, anim, hierarchie):
        name_anim = anim
        if not hierarchie:
            parts_ns = anim.split(':')
            num = len(parts_ns)
            ns = ''
            if num > 1:
                ns = ':'.join(parts_ns[:num - 1]) + ':'

            name_raw = parts_ns[-1].split('|')[-1]
            name_anim = ns + name_raw
        return name_anim

    def get_INFval(self, inf):
        VAL = 0
        if inf == 'constant':
            INF = 0
        elif inf == 'linear':
            INF = 1
        elif inf == 'constant':
            INF = 2
        elif inf == 'cycle':
            INF = 3
        elif inf == 'cycleRelative':
            INF = 4
        elif inf == 'oscillate':
            INF = 5
        print(INF)  # useless?
        return VAL

    def add_offset(self, timeline, offset):
        start = timeline[0]
        end = timeline[1]
        if start < offset:
            end = end + offset
        elif start > offset:
            end = end - (start - offset)

        return [offset, end]

    def get_offset(self, frame, timelineOrig, timeOffset):
        start = timelineOrig[0]
        offset = 0.0

        if start < timeOffset:
            offset = timeOffset - start
        elif start > timeOffset:
            offset = - (start - timeOffset)

        return frame + offset

    def get_dataAnimNameClean(self, hierarchie, data):
        data_dagClean = {}
        if hierarchie:
            data_dagClean = data
        else:
            for node in list(data.keys()):
                name = ie_ut.get_nameAnim(node, hierarchie=False, ns=False)
                data_dagClean[name] = data[node]
        return data_dagClean

    def get_dataSNR(self, data, data_SNR):
        data_dagSNR = {}
        for node in list(data.keys()):
            name = ''
            for search in list(data_SNR.keys()):
                if search in node:
                    if not name:
                        name = node.replace(search, data_SNR[search])
                    else:
                        name = name.replace(search, data_SNR[search])
                else:
                    name = name
            if not name:
                name = node
            data_dagSNR[name] = data[node]
        return data_dagSNR

    def read_anim(
            self, hierarchie=True, timeOffset=0.0, reverseAnim=False,
            replaceAnim=False, layer=None, data_SNR=None):
        data = gut.read_JsonText(self.fileName)
        selection = cmds.ls(sl=True)
        list_node = []

        data_dag = data['dagNodes']
        timelineOrig = data['timeline']
        timeline = self.add_offset(timelineOrig, timeOffset)
        not_applied = []
        data_dagClean = {}
        data_toUse = {}

        # refaire la liste avec le fullpath des obj
        for i in range(len(selection)):
            name = ie_ut.get_nameAnim(
                selection[i], hierarchie=hierarchie, ns=hierarchie)
            list_node.append(name)
        data_dagClean = self.get_dataAnimNameClean(hierarchie, data_dag)
        data_toUse = data_dagClean

        # SEARCH AND REPLACE
        if data_SNR:
            data_toUse = self.get_dataSNR(data_dagClean, data_SNR)

        # print 'timelineOrig', timelineOrig
        # print 'timelineReal', timeline
        for i in range(len(list_node)):
            item = list_node[i]
            node = selection[i]
            if replaceAnim:
                cmds.cutKey(node, t=(timeline[0], timeline[1]), cl=True)

            if item in list(data_toUse.keys()):
                data_anim = data_toUse[item]
                if self.specAnim in list(data_anim.keys()):
                    data_chan = data_anim[self.specAnim]
                    obj_tmp = cmds.group(n='read_anim_tmp', em=True)
                    mut.copy_IEattr(node, obj_tmp, list_attr=list(data_chan.keys()))
                    for attr in list(data_chan.keys()):
                        if cmds.objExists(node + '.' + attr):
                            data_attrs = data_chan[attr]
                            if self.specStatic in data_attrs:
                                value = data_attrs[self.specStatic]['value']
                                cmds.setAttr(obj_tmp + '.' + attr, value)
                            else:
                                # input      = data_attrs['inputType']
                                # output     = data_attrs['outputType']
                                preInf = data_attrs['preInf']
                                postInf = data_attrs['postInf']
                                weighted = data_attrs['weighted']
                                data_frame = data_attrs[self.specKeys]
                                curAttr = obj_tmp + '.' + attr

                                for frame in list(data_frame.keys()):
                                    time = float(frame)
                                    data_keys = data_frame[frame]
                                    value = data_keys['value']
                                    breakDown = data_keys['breakDown']
                                    tanLock = data_keys['tanLock']
                                    inTan = data_keys['inTan']
                                    inAngle = data_keys['inAngle']
                                    inWeight = data_keys['inWeight']
                                    outTan = data_keys['outTan']
                                    outAngle = data_keys['outAngle']
                                    outWeight = data_keys['outWeight']

                                    newTime = self.get_offset(
                                        time, timelineOrig, timeOffset)

                                    cmds.setKeyframe(
                                        obj_tmp, at=attr, t=newTime, v=value,
                                        bd=breakDown)
                                    cmds.keyTangent(
                                        curAttr, lock=tanLock,
                                        t=(newTime, newTime))

                                    if weighted == 1:
                                        cmds.keyTangent(
                                            curAttr, e=True,
                                            weightedTangents=True)
                                        cmds.keyTangent(
                                            curAttr, e=True,
                                            t=(newTime, newTime),
                                            weightLock=weighted)

                                    if inTan == 'fixed':
                                        cmds.keyTangent(
                                            curAttr, e=True, a=True,
                                            t=(newTime, newTime), itt=inTan,
                                            ia=inAngle, iw=inWeight)
                                    if outTan == 'fixed':
                                        cmds.keyTangent(
                                            curAttr, e=True, a=True,
                                            t=(newTime, newTime), ott=outTan,
                                            oa=outAngle, ow=outWeight)

                                # Aplly infinity
                                connection = cmds.listConnections(
                                    curAttr, d=False, s=True)[0]
                                anim_crv = connection

                                cmds.setAttr(
                                    anim_crv + '.preInfinity',
                                    self.get_INFval(preInf))
                                cmds.setAttr(
                                    anim_crv + '.postInfinity',
                                    self.get_INFval(postInf))

                    do_copyKey = cmds.copyKey(
                        obj_tmp, t=(timeline[0], timeline[1]))

                    if do_copyKey:
                        cmds.pasteKey(node)

                    # Reverse Anim
                    if reverseAnim:
                        pivot_a = (timeline[1] + timeline[0]) / 2
                        cmds.scaleKey(
                            node, t=(timeline[0], timeline[1]),
                            timePivot=pivot_a, timeScale=-1)

                    cmds.delete(obj_tmp)

                if self.specStatic in list(data_anim.keys()):
                    attr_values = data_anim[self.specStatic]
                    for i, e in enumerate(attr_values.keys()):
                        curAttr = node + '.' + list(attr_values.keys())[i]
                        val = attr_values[e]
                        try:
                            cmds.setAttr(curAttr, val)
                        except Exception:
                            pass
            else:
                not_applied.append(node)

        # if not_applied:
        #     print 'Anim was not apllied on:'
        #     for node in not_applied:
        #         print '    ', node

        print('\n>> Read Anim DONE')

    def read_static(self, hierarchie=True, data_SNR=None):
        data = gut.read_JsonText(self.fileName)
        selection = cmds.ls(sl=True)
        data_pose = data[self.specStatic]
        # data_poseClean = {}
        data_toUse = {}

        data_dagClean = self.get_dataAnimNameClean(hierarchie, data_pose)
        data_toUse = data_dagClean
        # SEARCH AND REPLACE
        if data_SNR:
            data_toUse = self.get_dataSNR(data_dagClean, data_SNR)

        for node in selection:
            name = node
            if hierarchie:
                name = ie_ut.get_nameAnim(node, hierarchie=True)
            if not hierarchie:
                name = node.split(':')[-1]
            if name in list(data_toUse.keys()):
                data_attrs = data_toUse[name]
                for attr in list(data_attrs.keys()):
                    curAttr = node + '.' + attr
                    value = data_attrs[attr]
                    try:
                        exists = cmds.objExists(curAttr)
                        locked = cmds.getAttr(curAttr, lock=True)
                        if exists and not locked:
                            cmds.setAttr(curAttr, value)
                    except Exception:
                        pass
