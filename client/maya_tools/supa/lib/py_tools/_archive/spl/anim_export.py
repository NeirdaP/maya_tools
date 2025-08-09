import maya.cmds as cmds
from maya_tools.supa.lib.py_tools.cgirard_utilities import general_utilities
from maya_tools.supa.lib.py_tools.cgirard_utilities import maya_utilities
from maya_tools.supa.lib.py_tools.spl import anim_IE_utilities
import supa.lib.py_tools.debug_lib as dg

# import os
# import sys

# def import_commands():
#     this_path = os.path.dirname(__file__)
#     path = this_path.replace(
#         'utilities_lib\\commands_utilities\\anim_importExport', '')
#     if not path in sys.path:
#         sys.path.append(path)
# import_commands()

# import utilities_lib.general_utilities.general_utilities as general_utilities
# import utilities_lib.maya_utilities.maya_utilities as maya_utilities
# import anim_IE_utilities

# reload(general_utilities)
# reload(maya_utilities)
# reload(anim_IE_utilities)


gut = general_utilities.general_utilities()
mut = maya_utilities.maya_utilities()
ie_ut = anim_IE_utilities.anim_IE_utilities()


class anim_export:
    def __init__(self, *args):
        self.fileName = args[0]

        self.debug = 1

        # NAME
        self.specAnim = 'anim'
        self.specCached = 'cached'
        self.specStatic = 'static'
        self.specConstraint = 'constraint'
        self.specKeys = 'keys'

    # STOCK ###
    def write_anim(self, isAnim=False, isStatic=False, timeline=None):
        data_final = {}

        # ANIMATION KEYS
        if isAnim:
            if not timeline:
                data_final['timeline'] = self.get_timeline()
            else:
                data_final['timeline'] = timeline
            data_final['dagNodes'] = self.get_animKeysData(timeline=timeline)
        if isStatic:
            data_final['static'] = self.get_staticData(hierarchie=True)

        # ---------- #
        # WRITE FILE #
        if data_final:
            gut.write_JsonText('Export pose/anim', data_final, self.fileName)

    def get_timeline(self):
        start_fr = cmds.playbackOptions(q=True, minTime=True)
        end_fr = cmds.playbackOptions(q=True, maxTime=True)
        return [start_fr, end_fr]

    def get_animLayerData(self, anim_layers):
        data = {}
        for layer in anim_layers:
            data_layer = {}
            data_layer['mute'] = cmds.animLayer(layer, q=True, mute=True)
            data_layer['lock'] = cmds.animLayer(layer, q=True, lock=True)
            data_layer['solo'] = cmds.animLayer(layer, q=True, solo=True)
            data_layer['override'] = cmds.animLayer(
                layer, q=True, override=True)
            data_layer['passthrough'] = cmds.animLayer(
                layer, q=True, passthrough=True)
            data_layer['preferred'] = cmds.animLayer(
                layer, q=True, preferred=True)
            data_layer['weight'] = cmds.animLayer(layer, q=True, weight=True)
            data_layer['rotationAccumulationMode'] = cmds.getAttr(
                layer + '.rotationAccumulationMode')
            data_layer['scaleAccumulationMode'] = cmds.getAttr(
                layer + '.scaleAccumulationMode')
            data_layer['parent'] = cmds.animLayer(layer, q=True, p=True)

            data[layer] = data_layer
        return data

    def get_animKeysData(
            self, hierarchie=True, cached=False, static=False, timeline=None):
        sel = cmds.ls(sl=True)
        if not sel:
            cmds.error('Nothing is selected')

        chanKeys = {}
        # timeline  = self.get_timeline()

        for anim in sel:
            anim = ie_ut.get_nameAnim(anim, hierarchie=hierarchie)
            chanKeys.update(
                {
                    anim: self.get_animData(
                        anim, timeline, cached=cached, static=static)
                }
            )

        return chanKeys

    def get_animData(
            self, anim_controller, timeline, cached=False,
            static=False, layer=None):

        debug = self.debug
        data_anim = {}

        all_attrs = []
        all_attrs = cmds.listAttr(anim_controller, k=True, locked=False)
        dg.dPrint(2, debug, "all_attrs: '{}'".format(all_attrs))

        if not all_attrs:
            print((
                "listAttr on object '{}' returns: '{}'."
                .format(anim_controller, all_attrs)))
            return data_anim

        valid_attrs = []
        for attr in all_attrs:
            try:
                typeAt = cmds.getAttr(
                    '{}.{}'.format(anim_controller, attr), type=True)
                if typeAt not in ['double3', 'string']:
                    valid_attrs.append(attr)
            except Exception:
                pass

        if not valid_attrs:
            print(("listAttr on object '{}' returns: '{}'.".format(all_attrs)))
            return data_anim

        # chanKeys = {}
        channels = {}
        atSaveTyp = {}  # dico
        data_constraint = {}
        animKeys, staticKeys = {}, {}
        atKeyable, attrs_constraints = [], []  # list
        saveType_anim = 'animated'
        saveType_cached = 'cached'
        saveType_static = 'static'

        obj_tmp = cmds.group(n='write_anim_tmp', em=True)

        # Copy unexisting attributes on obj_tmp
        for attr in valid_attrs:
            try:
                if not cmds.getAttr(anim_controller + '.' + attr, lock=True):
                    atKeyable.append(attr)
            except Exception:
                pass

        attr_to_rm = mut.copy_IEattr(
            anim_controller, obj_tmp, list_attr=atKeyable)
        if attr_to_rm:
            atKeyable = list(set(atKeyable).difference(set(attr_to_rm)))

        do_copyKey = cmds.copyKey(
            anim_controller, t=(timeline[0], timeline[1]))
        if do_copyKey:
            cmds.pasteKey(obj_tmp)
            # Search for constraints
            data_constraint, attrs_constraints = self.get_contraintOfObject(
                anim_controller)
        else:
            cmds.warning(
                'There was no anim_controller to copy from object :  {}'
                .format(anim_controller))
            cmds.warning('Saving as a STATIC pose')

        # Determine static or anim_controller type
        for attr in atKeyable:
            connections = []
            try:
                connections = cmds.listConnections(
                    obj_tmp + '.' + attr, d=False, s=True)
            except Exception:
                pass

            if not connections or static or not do_copyKey:
                atSaveTyp[attr] = saveType_static
                channels[attr] = None
            else:
                anpl = connections[0]
                channels[attr] = anpl
                if cached and (attrs_constraints and attr in attrs_constraints):
                    atSaveTyp[attr] = saveType_cached
                else:
                    atSaveTyp[attr] = saveType_anim

        # Getting keys data
        for attr in atKeyable:
            curAttr = obj_tmp + '.' + attr
            chan = channels[attr]
            has_keys = cmds.keyframe(obj_tmp, q=True)
            chanParam = {}

            if has_keys and len(has_keys):
                allKeys = {}
                key_keys = self.specKeys

                if atSaveTyp[attr] == saveType_static or static:
                    key_keys = self.specStatic
                    allKeys.update({'value': self.get_staticValue(curAttr)})
                else:
                    preInf = cmds.getAttr(chan + '.preInfinity')
                    preINF = self.get_INF(preInf)

                    postInf = cmds.getAttr(chan + '.postInfinity')
                    postINF = self.get_INF(postInf)

                    weighted = cmds.getAttr(chan + '.weightedTangents')

                    if atSaveTyp[attr] == saveType_anim:
                        allKeys.update(self.get_keysData(chan, timeline))
                    elif atSaveTyp[attr] == saveType_cached:
                        key_keys = self.specCached
                        allKeys.update(self.get_cachedData(curAttr, timeline))

                    chanParam['inputType'] = self.get_animCurveType(
                        chan, search_input=True)
                    chanParam['outputType'] = self.get_animCurveType(
                        chan, search_output=True)
                    chanParam['weighted'] = weighted
                    chanParam['preInf'] = preINF
                    chanParam['postInf'] = postINF
                chanParam[key_keys] = allKeys

                animKeys[attr] = chanParam
            else:
                staticKeys[attr] = self.get_staticValue(curAttr)

        if animKeys:
            spec = self.specAnim
            if layer:
                spec = layer
            data_anim[spec] = animKeys
        if staticKeys:
            data_anim[self.specStatic] = staticKeys
        if attrs_constraints:
            data_anim[self.specConstraint] = data_constraint

        cmds.delete(obj_tmp)

        return data_anim

    def is_animCurve(self, node):
        anim_curves = [
            'animCurveTA', 'animCurveTL', 'animCurveTT', 'animCurveTU']
        if cmds.nodeType(node) in anim_curves:
            return 1
        else:
            return 0

    def get_contraintFromPairBlend(self, node):
        TX = cmds.getAttr(node + '.translateXMode')
        TY = cmds.getAttr(node + '.translateYMode')
        TZ = cmds.getAttr(node + '.translateZMode')
        R = cmds.getAttr(node + '.rotateMode')
        name_plug = ''

        data_constraint = {}
        type_constraint = ''
        if (TX == 0 or TY == 0 or TZ == 0) and not R == 0:
            type_constraint = 'pointConstraint'
        elif (not TX == 0 or not TY == 0 or not TZ == 0) and R == 0:
            type_constraint = 'orientConstraint'
        elif TX == 0 and TY == 0 and TZ == 0 and R == 0:
            type_constraint = 'parentConstraint'

        if TX == 0:
            name_plug = 'inTranslateX2'
        elif TY == 0:
            name_plug = 'inTranslateY2'
        elif TZ == 0:
            name_plug = 'inTranslateZ2'
        elif R == 0:
            name_plug = 'inRotateX2'

        constraint = cmds.listConnections(node + '.' + name_plug)[0]
        data_constraint['nameConstraint'] = constraint

        driver = cmds.listConnections(
            constraint + '.target[0].targetParentMatrix')[0]
        data_constraint['driver'] = driver

        if (TX == 0 or TY == 0 or TZ == 0) and not R == 0:
            offset_T = cmds.getAttr(
                constraint + '.target[0].targetOffsetTranslate')[0]
            rest_T = cmds.getAttr(constraint + '.restTranslate')[0]
            data_constraint['offset_T'] = offset_T
            data_constraint['rest_T'] = rest_T
        elif (not TX == 0 or not TY == 0 or not TZ == 0) and R == 0:
            offset_R = cmds.getAttr(
                constraint + '.target[0].targetOffsetRotate')[0]
            rest_R = cmds.getAttr(constraint + '.restRotate')[0]
            data_constraint['offset_R'] = offset_R
            data_constraint['rest_R'] = rest_R
        elif TX == 0 and TY == 0 and TZ == 0 and R == 0:
            offset_T = cmds.getAttr(
                constraint + '.target[0].targetOffsetTranslate')[0]
            offset_R = cmds.getAttr(
                constraint + '.target[0].targetOffsetRotate')[0]
            rest_T = cmds.getAttr(constraint + '.restTranslate')[0]
            rest_R = cmds.getAttr(constraint + '.restRotate')[0]
            data_constraint['offset_T'] = offset_T
            data_constraint['rest_T'] = rest_T
            data_constraint['offset_R'] = offset_R
            data_constraint['rest_R'] = rest_R

        return {type_constraint: data_constraint}

    def get_contraintOfObject(self, node):
        children = cmds.listRelatives(node, c=True)
        data_constraint, all_constraint = {}, {}
        to_cache = []

        if children:
            for c in children:
                try:
                    type_cstrt = cmds.nodeType(c)
                    constraint_types = [
                        'pointConstraint', 'orientConstraint',
                        'parentConstraint', 'scaleConstraint']
                    if type_cstrt in constraint_types:
                        driver = cmds.listConnections(
                            c + '.target[0].targetParentMatrix')[0]
                        data_constraint['driver'] = driver
                        if type_cstrt == 'parentConstraint':
                            offset_T = cmds.getAttr(
                                c + '.target[0].targetOffsetTranslate')[0]
                            offset_R = cmds.getAttr(
                                c + '.target[0].targetOffsetRotate')[0]
                            rest_T = cmds.getAttr(c + '.restTranslate')[0]
                            rest_R = cmds.getAttr(c + '.restRotate')[0]
                            data_constraint['offset_T'] = offset_T
                            data_constraint['rest_T'] = rest_T
                            data_constraint['offset_R'] = offset_R
                            data_constraint['rest_R'] = rest_R
                            translates = [
                                'translateX', 'translateY', 'translateZ']
                            rotates = [
                                'rotateX', 'rotateY', 'rotateZ']
                            scales = [
                                'scaleX', 'scaleY', 'scaleZ']
                            attributes = translates + rotates
                            to_cache = to_cache + attributes
                        else:
                            offset = cmds.getAttr(c + '.offset')
                            data_constraint['offset'] = offset
                            if type_cstrt == 'pointConstraint':
                                to_cache = to_cache + translates
                                rest_T = cmds.getAttr(c + '.restTranslate')[0]
                                data_constraint['rest_T'] = rest_T
                            elif type_cstrt == 'orientConstraint':
                                to_cache = to_cache + rotates
                                rest_R = cmds.getAttr(c + '.restRotate')[0]
                                data_constraint['rest_R'] = rest_R
                            elif type_cstrt == 'scaleConstraint':
                                to_cache = to_cache + scales
                        all_constraint[type_cstrt] = data_constraint
                except Exception:
                    pass

        return all_constraint, to_cache

    def get_animCrvFromPairBlend(self, anim, at, dico=False):
        co = cmds.listConnections(anim + '.' + at, s=True, p=True)[0]
        co = co.replace('out', 'in')
        channels = {}
        connection = ''

        try:
            co1 = cmds.listConnections(co + '1', d=True)[0]
            co2 = cmds.listConnections(co + '2', d=True)[0]
            if self.is_animCurve(co1):
                channels[at] = co1
                connection = co1
            elif self.is_animCurve(co2):
                channels[at] = co2
                connection = co2
        except Exception:
            pass

        if dico:
            return channels
        else:
            return connection

    def get_keysData(self, chan, timeline):
        keys = cmds.keyframe(chan, q=True, time=(timeline[0], timeline[1]))
        values = cmds.keyframe(
            chan, q=True, vc=True, time=(timeline[0], timeline[1]))
        breakDown = cmds.keyframe(
            chan, q=True, breakdown=True, time=(timeline[0], timeline[1]))
        inTan = cmds.keyTangent(
            chan, q=True, itt=True, time=(timeline[0], timeline[1]))
        outTan = cmds.keyTangent(
            chan, q=True, ott=True, time=(timeline[0], timeline[1]))
        tanLock = cmds.keyTangent(
            chan, q=True, lock=True, time=(timeline[0], timeline[1]))
        weightLock = cmds.keyTangent(
            chan, q=True, weightLock=True, time=(timeline[0], timeline[1]))
        inAngle = cmds.keyTangent(
            chan, q=True, inAngle=True, time=(timeline[0], timeline[1]))
        outAngle = cmds.keyTangent(
            chan, q=True, outAngle=True, time=(timeline[0], timeline[1]))
        inWeight = cmds.keyTangent(
            chan, q=True, inWeight=True, time=(timeline[0], timeline[1]))
        outWeight = cmds.keyTangent(
            chan, q=True, outWeight=True, time=(timeline[0], timeline[1]))

        allKeys = {}
        for i in range(len(keys)):
            keysVal = {}
            bd = 0
            if breakDown:
                if keys[i] in breakDown:
                    bd = 1

            keysVal = {'value': values[i],
                       'inTan': inTan[i],
                       'outTan': outTan[i],
                       'tanLock': tanLock[i],
                       'weightLock': weightLock[i],
                       'breakDown': bd,
                       'inWeight': inWeight[i],
                       'outWeight': outWeight[i],
                       'inAngle': inAngle[i],
                       'outAngle': outAngle[i]}
            allKeys[keys[i]] = keysVal
        return allKeys

    def get_cachedData(self, curAttr, timeline):
        allKeys = {}
        for frame in range(int(timeline[0]), int(timeline[1])):
            val = cmds.getAttr(curAttr, t=frame)
            allKeys[frame] = val
        return allKeys

    def get_staticValue(self, curAttr):
        return cmds.getAttr(curAttr)

    def get_animCurveType(
            self, channel, search_input=False, search_output=False):
        nt = cmds.nodeType(channel)
        if search_input:
            spec_chan = nt[-2]
            if spec_chan == 'T':
                return 'time'
            elif spec_chan == 'U':
                return 'double'
        elif search_output:
            spec_chan = nt[-1]
            if spec_chan == 'L':
                return 'distance'
            elif spec_chan == 'A':
                return 'angle'
            elif spec_chan == 'T':
                return 'time'
            elif spec_chan == 'U':
                return 'double'

    def get_INF(self, val):
        INF = ''
        if val == 0:
            INF = 'constant'
        elif val == 1:
            INF = 'linear'
        elif val == 2:
            INF = 'constant'
        elif val == 3:
            INF = 'cycle'
        elif val == 4:
            INF = 'cycleRelative'
        elif val == 5:
            INF = 'oscillate'
        return INF

    def get_staticData(self, hierarchie=True):
        sel = cmds.ls(sl=True)
        data_node = {}
        for node in sel:
            name = ie_ut.get_nameAnim(node, hierarchie=hierarchie)
            all_attrs = cmds.listAttr(name, k=True, u=True)
            attrs = all_attrs
            if attrs:
                for at in all_attrs:
                    try:
                        typeAt = cmds.getAttr(name + '.' + at, type=True)
                        if typeAt in ['double3', 'string']:
                            attrs.remove(at)
                    except Exception:
                        pass
                data_attr = {}
                try:
                    for at in attrs:
                        curAttr = node + '.' + at
                        value = cmds.getAttr(curAttr)
                        data_attr[at] = value
                    if data_attr:
                        data_node[name] = data_attr
                except Exception:
                    pass
        return data_node
