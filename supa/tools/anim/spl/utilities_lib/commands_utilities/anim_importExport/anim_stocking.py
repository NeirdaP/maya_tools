###### WIP
### First try at anim import export
###
### with constraint and layer
###
###############################

import maya.cmds as cmds

from general_utilities.general_utilities import general_utilities as gut

class anim_stocking:
    def __init__(self):
        self.fileName = 'E:/System/profiles/cgirard/Documents/test3.json'

        ## NAME
        self.specAnim, self.specCached, self.specStatic, self.specConstraint, self.specKeys = 'anim', 'cached', 'static', 'constraint', 'keys'

    def get_nameAnim(self, anim, hierarchie):
        name_anim = ''
        if hierarchie:
            fp    = cmds.listRelatives(anim, f=True)
            parts = fp[0].split('|')
            name_anim = '|'.join(parts[:-1])
        else:
            parts = anim.split(':')
            name_anim = parts[0]
        return name_anim

    ### STOCK ###
    def write_animLikeATOM(self):
        data_final = {}

        # ANIM LAYERS
        data_final['animLayers'] = self.get_animLayersOfSelection(relatedLayers=True)
        data_animLayers = self.get_animLayersOfSelection(relatedAnim=True)
        # ANIMATION KEYS
        # data_final['dagNodes'] = self.get_animKeysData(data_animLayers)
        # data_final['timeline'] = self.get_timeline()

        # ---------- #
        # WRITE FILE #
        gut().write_JsonText('Animation', data_final, self.fileName)
        pass

    def get_timeline(self):
        start_fr = cmds.playbackOptions(q=True, minTime=True)
        end_fr   = cmds.playbackOptions(q=True, maxTime=True)
        return  [start_fr, end_fr]

    def get_animLayersOfSelection(self, relatedLayers=False, relatedAnim=False):
        sel = cmds.ls(sl=True)
        all_layers  = cmds.ls(type='animLayer')
        layers_cln  = []
        anim_relLay = {}
        data_layers = {}

        for layer in all_layers:
            if not layer == 'BaseAnimation':
                all_dag = cmds.listConnections(layer + '.dagSetMembers', s=True)
                if all_dag:
                    matching_obj = list(set(all_dag) & set(sel))
                    if matching_obj:
                        layers_cln.append(layer)
                        for obj in matching_obj:
                            try:
                                new_list = anim_relLay[obj] + [layer]
                                anim_relLay[obj] = new_list
                            except:
                                anim_relLay[obj] = ['BaseAnimation', layer]
            else:
                layers_cln.append('BaseAnimation')

        if relatedLayers:
            data_layers.update(self.get_animLayerData(layers_cln))
            return data_layers
        elif relatedAnim:
            return anim_relLay

    def get_animLayerData(self, anim_layers):
        data = {}
        for layer in anim_layers:
            data_layer = {}
            data_layer['mute']        = cmds.animLayer(layer, q=True, mute=True)
            data_layer['lock']        = cmds.animLayer(layer, q=True, lock=True)
            data_layer['solo']        = cmds.animLayer(layer, q=True, solo=True)
            data_layer['override']    = cmds.animLayer(layer, q=True, override=True)
            data_layer['passthrough'] = cmds.animLayer(layer, q=True, passthrough=True)
            data_layer['preferred']   = cmds.animLayer(layer, q=True, preferred=True)
            data_layer['weight']      = cmds.animLayer(layer, q=True, weight=True)
            data_layer['rotationAccumulationMode'] = cmds.getAttr(layer + '.rotationAccumulationMode')
            data_layer['scaleAccumulationMode']    = cmds.getAttr(layer + '.scaleAccumulationMode')
            data_layer['parent']      = cmds.animLayer(layer, q=True, p=True)

            data[layer] = data_layer
        return data

    def get_animKeysData(self, data_animLayers, hierarchie=True, cached=False, static=False):
        sel = cmds.ls(sl=True)
        if not sel:
            cmds.error('Nothing is selected')

        chanKeys  = {}
        timeline  = self.get_timeline()
        layer_vis = {}

        for layer in cmds.ls(type='animLayer'):
            mute = cmds.animLayer(layer, q=True, mute=True)
            layer_vis = {layer:mute}
            cmds.animLayer(layer, e=True, mute=False, sel=False)

        for anim in sel:
            anim = self.get_nameAnim(anim, hierarchie)
            if anim in data_animLayers.keys():
                data_animWLayers = {}
                for layer in data_animLayers[anim]:
                    cmds.animLayer(layer, e=True, sel=True)
                    data_animWLayers.update(self.get_animData(anim, timeline, cached=cached, static=static, layer=layer))
                    cmds.animLayer(layer, e=True, sel=False)
                chanKeys.update({anim : data_animWLayers})
            else:
                chanKeys.update({anim : self.get_animData(anim, timeline, cached=cached, static=static)})

        for layer in layer_vis.keys():
            cmds.animLayer(layer, e=True, m=layer_vis[layer])

        return chanKeys

    def get_animData(self, anim, timeline, cached=False, static=False, layer=None):
        attrs = cmds.listAttr(anim, k=True)
        chanKeys, channels, atSaveTyp = {}, {}, {}  # dico
        data_constraint, data_anim = {}, {}
        animKeys, staticKeys = {}, {}
        atKeyable, attrs_constraints = [], []  # list
        saveType_anim, saveType_cached, saveType_static = 'animated', 'cached', 'static'

        obj_tmp = cmds.group(n='stock_anim_tmp', em=True)

        ## Copy unexisting attributes on obj_tmp
        for at in attrs:
            if not cmds.getAttr(anim + '.' + at, l=True):
                atKeyable.append(at)
                # if not cmds.objExists(obj_tmp + '.' +at):
                #     type_at = cmds.addAttr(anim+'.'+at, q=True, at=True)
                #     if type_at == 'enum':
                #         type_at = 'double'
                #     cmds.addAttr(obj_tmp, ln=at, at=type_at)
                #     cmds.setAttr(obj_tmp + '.' + at, k=True)
        self.copy_IEattr(anim, obj_tmp, list_attr=atKeyable)

        cmds.copyAttr(anim, obj_tmp, v=True)
        do_copyKey = cmds.copyKey(anim, t=(timeline[0], timeline[1]))
        if do_copyKey:
            cmds.pasteKey(obj_tmp, t=(timeline[0], timeline[1]))
            ## Search for constraints
            data_constraint, attrs_constraints = self.get_contraintOfObject(anim)
        else:
            cmds.warning('There was no anim to copy from object :  ' + anim)
            cmds.warning('Saving as a STATIC pose')

        ## Determine static or anim type
        for at in attrs:
            connections = cmds.listConnections(obj_tmp + '.' + at, d=False, s=True)
            if not connections or static or not do_copyKey:
                atSaveTyp[at] = saveType_static
                channels[at]  = None
            else:
                anpl = connections[0]
                channels[at] = anpl
                if cached and (attrs_constraints and at in attrs_constraints):
                    atSaveTyp[at] = saveType_cached
                else:
                    atSaveTyp[at] = saveType_anim

        ## Getting keys data
        for at in atKeyable:
            curAttr   = obj_tmp + '.' + at
            chan      = channels[at]
            has_keys  = cmds.keyframe(obj_tmp, q=True)
            chanParam = {}

            if has_keys and len(has_keys):
                allKeys = {}
                key_keys = self.specKeys

                if atSaveTyp[at] == saveType_static or static:
                    key_keys = self.specStatic
                    allKeys.update({'value': self.get_staticData(curAttr)})
                else:
                    preInf = cmds.getAttr(chan + '.preInfinity')
                    preINF = self.get_INF(preInf)

                    postInf = cmds.getAttr(chan + '.postInfinity')
                    postINF = self.get_INF(postInf)

                    weighted = cmds.getAttr(chan + '.weightedTangents')

                    if atSaveTyp[at] == saveType_anim:
                        allKeys.update(self.get_keysData(chan, timeline))
                    elif atSaveTyp[at] == saveType_cached:
                        key_keys = self.specCached
                        allKeys.update(self.get_cachedData(curAttr, timeline))

                    chanParam['inputType'] = self.get_animCurveType(chan, search_input=True)
                    chanParam['outputType'] = self.get_animCurveType(chan, search_output=True)
                    chanParam['weighted'] = weighted
                    chanParam['preInf'] = preINF
                    chanParam['postInf'] = postINF
                chanParam[key_keys] = allKeys

                animKeys[at] = chanParam
            else:
                staticKeys[at] = self.get_staticData(curAttr)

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
        if cmds.nodeType(node) in ['animCurveTA', 'animCurveTL', 'animCurveTT', 'animCurveTU']:
            return 1
        else:
            return 0

    def get_contraintFromPairBlend(self, node):
        TX = cmds.getAttr(node + '.translateXMode')
        TY = cmds.getAttr(node + '.translateYMode')
        TZ = cmds.getAttr(node + '.translateZMode')
        R  = cmds.getAttr(node + '.rotateMode')
        name_plug = ''

        data_constraint = {}
        type_constraint = ''
        if (TX==0 or TY==0 or TZ==0) and not R==0:
            type_constraint = 'pointConstraint'
        elif (not TX==0 or not TY==0 or not TZ==0) and R==0:
            type_constraint = 'orientConstraint'
        elif TX==0 and TY==0 and TZ==0 and R==0:
            type_constraint = 'parentConstraint'

        if TX==0:
            name_plug = 'inTranslateX2'
        elif TY==0:
            name_plug = 'inTranslateY2'
        elif TZ==0:
            name_plug = 'inTranslateZ2'
        elif R==0:
            name_plug = 'inRotateX2'

        constraint = cmds.listConnections(node + '.' + name_plug)[0]
        data_constraint['nameConstraint'] = constraint

        driver = cmds.listConnections(constraint + '.target[0].targetParentMatrix')[0]
        data_constraint['driver'] = driver


        if (TX==0 or TY==0 or TZ==0) and not R==0:
            offset_T = cmds.getAttr(constraint + '.target[0].targetOffsetTranslate')[0]
            rest_T   = cmds.getAttr(constraint + '.restTranslate')[0]
            data_constraint['offset_T'] = offset_T
            data_constraint['rest_T']   = rest_T
        elif (not TX==0 or not TY==0 or not TZ==0) and R==0:
            offset_R = cmds.getAttr(constraint + '.target[0].targetOffsetRotate')[0]
            rest_R   = cmds.getAttr(constraint + '.restRotate')[0]
            data_constraint['offset_R'] = offset_R
            data_constraint['rest_R']   = rest_R
        elif TX==0 and TY==0 and TZ==0 and R==0:
            offset_T = cmds.getAttr(constraint + '.target[0].targetOffsetTranslate')[0]
            offset_R = cmds.getAttr(constraint + '.target[0].targetOffsetRotate')[0]
            rest_T   = cmds.getAttr(constraint + '.restTranslate')[0]
            rest_R   = cmds.getAttr(constraint + '.restRotate')[0]
            data_constraint['offset_T'] = offset_T
            data_constraint['rest_T']   = rest_T
            data_constraint['offset_R'] = offset_R
            data_constraint['rest_R']   = rest_R

        return {type_constraint:data_constraint}

    def get_contraintOfObject(self, node):
        children = cmds.listRelatives(node, c=True)
        data_constraint, all_constraint = {}, {}
        to_cache = []

        for c in children:
            type_cstrt = cmds.nodeType(c)
            if type_cstrt in ['pointConstraint', 'orientConstraint', 'parentConstraint', 'scaleConstraint']:
                driver = cmds.listConnections(c + '.target[0].targetParentMatrix')[0]
                data_constraint['driver'] = driver
                if type_cstrt == 'parentConstraint':
                    offset_T = cmds.getAttr(c + '.target[0].targetOffsetTranslate')[0]
                    offset_R = cmds.getAttr(c + '.target[0].targetOffsetRotate')[0]
                    rest_T   = cmds.getAttr(c + '.restTranslate')[0]
                    rest_R   = cmds.getAttr(c + '.restRotate')[0]
                    data_constraint['offset_T'] = offset_T
                    data_constraint['rest_T']   = rest_T
                    data_constraint['offset_R'] = offset_R
                    data_constraint['rest_R']   = rest_R
                    to_cache = to_cache + ['translateX', 'translateY', 'translateZ', 'rotateX', 'rotateY', 'rotateZ']
                else:
                    offset  = cmds.getAttr(c + '.offset')
                    data_constraint['offset'] = offset
                    if type_cstrt == 'pointConstraint':
                        to_cache = to_cache + ['translateX', 'translateY', 'translateZ']
                        rest_T = cmds.getAttr(c + '.restTranslate')[0]
                        data_constraint['rest_T'] = rest_T
                    elif type_cstrt == 'orientConstraint':
                        to_cache = to_cache + ['rotateX', 'rotateY', 'rotateZ']
                        rest_R = cmds.getAttr(c + '.restRotate')[0]
                        data_constraint['rest_R'] = rest_R
                    elif type_cstrt == 'scaleConstraint':
                        to_cache = to_cache + ['scaleX', 'scaleY', 'scaleZ']
                all_constraint[type_cstrt] = data_constraint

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
        except:
            pass

        if dico:
            return channels
        else:
            return connection

    def get_keysData(self, chan, timeline):
        keys       = cmds.keyframe(chan, q=True, time=(timeline[0], timeline[1]))
        values     = cmds.keyframe(chan, q=True, vc=True, time=(timeline[0], timeline[1]))
        breakDown  = cmds.keyframe(chan, q=True, breakdown=True, time=(timeline[0], timeline[1]))
        inTan      = cmds.keyTangent(chan, q=True, itt=True, time=(timeline[0], timeline[1]))
        outTan     = cmds.keyTangent(chan, q=True, ott=True, time=(timeline[0], timeline[1]))
        tanLock    = cmds.keyTangent(chan, q=True, lock=True, time=(timeline[0], timeline[1]))
        weightLock = cmds.keyTangent(chan, q=True, weightLock=True, time=(timeline[0], timeline[1]))
        inAngle    = cmds.keyTangent(chan, q=True, inAngle=True, time=(timeline[0], timeline[1]))
        outAngle   = cmds.keyTangent(chan, q=True, outAngle=True, time=(timeline[0], timeline[1]))
        inWeight   = cmds.keyTangent(chan, q=True, inWeight=True, time=(timeline[0], timeline[1]))
        outWeight  = cmds.keyTangent(chan, q=True, outWeight=True, time=(timeline[0], timeline[1]))

        allKeys = {}
        for i in range(len(keys)):
            keysVal = {}
            bd      = 0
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

    def get_staticData(self, curAttr):
        return cmds.getAttr(curAttr)

    def get_animCurveType(self, channel, search_input=False, search_output=False):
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
        return VAL

    def copy_IEattr(self, node, obj_tmp, list_attr=None):
        toCopy = []
        if list_attr:
            toCopy = list_attr
        else:
            toCopy = cmds.listAttr(node, k=True, l=False)

        for attr in toCopy:
            if not cmds.objExists(obj_tmp + '.' + attr):
                type_at = cmds.addAttr(node + '.' + attr, q=True, at=True)
                if type_at == 'enum':
                    type_at = 'double'
                cmds.addAttr(obj_tmp, ln=attr, at=type_at)
                cmds.setAttr(obj_tmp + '.' + attr, k=True)

    ### READ ###
    def read_animLikeATOM(self):
        data = gut().read_JsonText(self.fileName)

        # AnimLayer
        if 'animLayers' in data.keys():
            for layer in data['animLayers']:
                if not cmds.animLayer(layer, q=True, ex=True):
                    cmds.animLayer(layer)
                    # attrs = data['animLayers'][layer]
                    # cmds.animLayer(layer, e=True,   mute=attrs['mute'],
                    #                                 lock=attrs['lock'],
                    #                                 solo=attrs['solo'],
                    #                                 override=attrs['override'],
                    #                                 passthrough=attrs['passthrough'],
                    #                                 preferred=attrs['preferred'],
                    #                                 weight=attrs['weight'],
                    #                                 parent=attrs['parent'],)
                    # cmds.setAttr(layer + '.rotationAccumulationMode', attrs['rotationAccumulationMode'])
                    # cmds.setAttr(layer + '.scaleAccumulationMode', attrs['scaleAccumulationMode'])


    def read_anim(self, hierarchie=True, timeOffset=0.0, reverseAnim=False, layer=None):
        filename  = self.fileName
        data      = gut().read_JsonText(filename)
        selection = cmds.ls(sl=True)
        if hierarchie:
            for i in range(len(selection)):
                name = self.get_nameAnim(selection[i], hierarchie)
                selection[i] = name

        data_dag = data['dagNodes']
        timeline = data['timeline']
        timeline = [timeline[0]+timeOffset, timeline[1]+timeOffset]
        not_applied = []
        for node in data_dag.keys():
            if node in selection:
                data_anim = data_dag[node]
                if self.specConstraint in data_anim.keys():
                    data_constraint = data_anim[self.specConstraint]
                    for type_constraint in data_constraint.keys():
                        param_cstrt = data_constraint[type_constraint]
                        driver      = param_cstrt['driver']

                        offset, offset_T, offset_R, rest_T, rest_R = '','','','', ''
                        if 'offset' in param_cstrt.keys():
                            offset   = param_cstrt['offset']
                        else:
                            offset_T = param_cstrt['offset_T']
                            offset_R = param_cstrt['offset_R']
                            rest_T = param_cstrt['rest_T']
                            rest_R = param_cstrt['rest_R']

                        # Check existing constraint
                        cstrt_ex = False
                        children = cmds.listRelatives(node, c=True)
                        for c in children:
                            if cmds.nodeType(c) == type_constraint:
                                driver_ex = cmds.listConnections(c + '.target[0].targetParentMatrix')[0]
                                # todo: Delete or force create another constraint node
                                if driver_ex == driver:
                                    cstrt_ex = True
                                    break
                        if cstrt_ex:
                            print 'constraint already exists on ', node
                        else:
                            cmds.warning('constraint does not exists or  "' + node + '"  is not constraint by the right driver  "' + driver + '"')
                            cmds.warning('If there was already a constraint, another one is going to be created on top.')
                            # Create Constraint
                            new_cstrt, name_cstrt = '', node + '_' + type_constraint
                            if type_constraint == 'pointConstraint':
                                new_cstrt = cmds.pointConstraint(driver, node, n=name_cstrt+'#')[0]
                                cmds.setAttr(new_cstrt + '.offset', offset[0], offset[1], offset[2])
                                cmds.setAttr(new_cstrt + '.restTranslate', rest_T[0], rest_T[1], rest_T[2])
                            elif type_constraint == 'orientConstraint':
                                new_cstrt = cmds.orientConstraint(driver, node, n=name_cstrt+'#')[0]
                                cmds.setAttr(new_cstrt + '.offset', offset[0], offset[1], offset[2])
                                cmds.setAttr(new_cstrt + '.restRotate', rest_R[0], rest_R[1], rest_R[2])
                            elif type_constraint == 'parentConstraint':
                                new_cstrt = cmds.parentConstraint(driver, node, n=name_cstrt+'#')[0]
                                cmds.setAttr(new_cstrt + '.target[0].targetOffsetTranslate', offset_T[0], offset_T[1], offset_T[2])
                                cmds.setAttr(new_cstrt + '.target[0].targetOffsetRotate', offset_R[0], offset_R[1], offset_R[2])
                                cmds.setAttr(new_cstrt + '.restTranslate', rest_T[0], rest_T[1], rest_T[2])
                                cmds.setAttr(new_cstrt + '.restRotate', rest_R[0], rest_R[1], rest_R[2])
                            elif type_constraint == 'scaleConstraint':
                                new_cstrt = cmds.scaleConstraint(driver, node, n=name_cstrt+'#')[0]
                                cmds.setAttr(new_cstrt + '.offset', offset[0], offset[1], offset[2])

                if self.specAnim in data_anim.keys():
                    data_chan = data_anim[self.specAnim]
                    obj_tmp = cmds.group(n='read_anim_tmp', em=True)[0]
                    self.copy_IEattr(node, obj_tmp, list_attr=data_chan.keys())
                    for attr in data_chan.keys():
                        # if not cmds.objExists(obj_tmp + '.' + attr):
                        #     type_at = cmds.addAttr(node + '.' + attr, q=True, at=True)
                        #     if type_at == 'enum':
                        #         type_at = 'double'
                        #     cmds.addAttr(obj_tmp, ln=attr, at=type_at)
                        #     cmds.setAttr(obj_tmp + '.' + attr, k=True)

                        data_attrs = data_chan[attr]
                        if self.specStatic in data_attrs:
                            value = data_attrs[self.specStatic]['value']
                            cmds.setAttr(obj_tmp + '.' + attr, value)
                        else:
                            input      = data_attrs['inputType']
                            output     = data_attrs['outputType']
                            preInf     = data_attrs['preInf']
                            postInf    = data_attrs['postInf']
                            weighted   = data_attrs['weighted']
                            data_frame = data_attrs[self.specKeys]
                            curAttr    = obj_tmp + '.' + attr

                            for frame in data_frame.keys():
                                time = float(frame) + timeOffset
                                data_keys = data_frame[frame]
                                value     = data_keys['value']
                                breakDown = data_keys['breakDown']
                                tanLock   = data_keys['tanLock']
                                inTan     = data_keys['inTan']
                                inAngle   = data_keys['inAngle']
                                inWeight  = data_keys['inWeight']
                                outTan    = data_keys['outTan']
                                outAngle  = data_keys['outAngle']
                                outWeight = data_keys['outWeight']

                                cmds.setKeyframe(obj_tmp, at=attr, t=time, v=value, bd=breakDown)
                                cmds.keyTangent(curAttr, l=tanLock, t=(time, time))

                                if weighted == 1:
                                    cmds.keyTangent(curAttr, e=True, weightedTangents=True)
                                    cmds.keyTangent(curAttr, e=True, t=(time, time), weightLock=weighted)

                                if inTan == 'fixed':
                                    cmds.keyTangent(curAttr, e=True, a=True, t=(time, time), itt=inTan, ia=inAngle, iw=inWeight)
                                if outTan == 'fixed':
                                    cmds.keyTangent(curAttr, e=True, a=True, t=(time, time), ott=outTan, io=outAngle, ow=outWeight)

                            # Aplly infinity
                            connection = cmds.listConnections(curAttr, d=False, s=True)[0]
                            anim_crv   = ''
                            if self.is_animCurve(connection):
                                anim_crv = connection
                            elif cmds.nodeType(connection) == 'pairBlend':
                                anim_crv = self.get_animCrvFromPairBlend(node, attr)


                            cmds.setAttr(anim_crv + '.preInfinity', self.get_INFval(preInf))
                            cmds.setAttr(anim_crv + '.postInfinity', self.get_INFval(postInf))

                    # Reverse Anim
                    if reverseAnim:
                        pivot_a = (timeline[1] + timeline[0]) / 2
                        cmds.scaleKey(node, t=(timeline[0], timeline[1]), timePivot=pivot_a, timeScale=-1)

                    do_copyKey = cmds.copyKey(obj_tmp, t=(timeline[0], timeline[1]))
                    if do_copyKey:
                        cmds.pasteKey(node, t=(timeline[0], timeline[1]))

                    cmds.delete(obj_tmp)


                if self.specStatic in data_anim.keys():
                    attr_values = data_anim[self.specStatic]
                    for i,e in enumerate(attr_values.keys()):
                        curAttr = node + '.' + attr_values.keys()[i]
                        val     = attr_values[e]
                        if not cmds.getAttr(curAttr, l=True):
                            cmds.setAttr(curAttr, val)
            else:
                not_applied.append(node)


        if not_applied:
            print 'Anim was not apllied on:'
            for node in not_applied:
                print '    ', node


        print '\n>> Read Anim DONE'