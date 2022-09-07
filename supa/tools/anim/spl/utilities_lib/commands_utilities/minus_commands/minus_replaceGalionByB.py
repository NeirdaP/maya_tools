# import sys
# import os

# def import_commands():
#     this_path = os.path.dirname(__file__)
#     path      = this_path.replace('\\utilities_lib\\commands_utilities\\minus_commands', '')
#     sys.path.append(path)
# import_commands()

import maya.cmds


class minus_replaceGalionByB:
    def __init__(self):
        self.balise = '[MINUS - REPLACE BY GALION_B]  '

        self.galion       = 'PROPS:galion:id001:ForAnim'
        self.pos_galion   = self.galion + ':POS_GALION_LOC'
        self.galion_b     = 'PROPS:galion_b:id001:ForAnim'
        self.pos_galion_b = self.galion_b + ':POS_GALION_B_LOC'

    def get_constraint_info(self, cstrt):
        source   = maya.cmds.listConnections('{0}.target[0].targetParentMatrix'.format(cstrt))[0]
        target   = maya.cmds.listConnections('{0}.constraintTranslate.constraintTranslateX'.format(cstrt))[0]
        offset_T = maya.cmds.getAttr('{0}.target[0].targetOffsetTranslate'.format(cstrt))[0]
        offset_R = maya.cmds.getAttr('{0}.target[0].targetOffsetRotate'.format(cstrt))[0]
        data     = {'source': source, 'target':target, 'offset_T': offset_T, 'offset_R': offset_R}
        return data

    def do_parentConstraint(self, data_constraint, new_target=''):
        for target, data in list(data_constraint.items()):
            if new_target:
                maya.cmds.delete(maya.cmds.parentConstraint(target, new_target))
                target = new_target

            print('{0}Constraint  {1}  by  {2}'.format(self.balise, target, data['source']))
            cstrt    = maya.cmds.parentConstraint(data['source'], target, mo=True)[0]
            offset_T = data['offset_T']
            offset_R = data['offset_R']
            maya.cmds.setAttr('{0}.target[0].targetOffsetTranslate'.format(cstrt), offset_T[0], offset_T[1], offset_T[2])
            maya.cmds.setAttr('{0}.target[0].targetOffsetRotate'.format(cstrt), offset_R[0], offset_R[1], offset_R[2])

    def file_anim(self):
        base_path = 'E:/System/profiles/cgirard/Desktop'
        sn        = maya.cmds.file(q=True, sn=True)
        parts_1   = sn.split('/')
        parts_2   = parts_1[-1].split('=')
        parts_3   = ''
        if len(parts_2) == 1:
            parts_3 = parts_2[0].split('-')
        elif len(parts_2) > 1:
            parts_3 = parts_2[1].split('-')

        filepath  = '{0}/{1}_galion_anim.json'.format(base_path, parts_3[0])

        return filepath

    def attach_fusee(self, root):
        loc_fusee = 'PROPS:fusee:id001:ForAnim:POS_FUSEE_LOC'
        if maya.cmds.objExists(loc_fusee):
            maya.cmds.parentConstraint(root, loc_fusee, mo=True)

    def re_constraint_props(self, ):
        all_objects = [self.pos_galion]
        all_anim    = ['c_position_anim', 'c_traj_anim', 'c_root_anim']

        for name in all_anim:
            all_objects.append('{0}:{1}'.format(self.galion, name))

        for obj in all_objects:
            constraints = maya.cmds.listConnections(obj, type='parentConstraint', d=True, s=False)
            all_cstrt   = list(set(constraints))
            for node in all_cstrt:
                data       = self.get_constraint_info(node)
                source_old = data['source']
                parts      = source_old.split(':')
                source_new = '{0}:{1}'.format(self.galion_b, parts[-1])
                data['source'] = source_new
                self.do_parentConstraint({data['target']:data})

    def unload_galion(self):
        RN = self.galion + 'RN'
        filename = maya.cmds.referenceQuery(RN, filename=True)
        maya.cmds.file(filename, unloadReference=RN)
        maya.cmds.file(removeReference=True, referenceNode=RN)

    def get_galion_data(self):
        cstrt = maya.cmds.listRelatives(self.pos_galion, c=True, type='parentConstraint')[0]
        self.data_galion = {}
        if cstrt:
            data = self.get_constraint_info(cstrt)
            self.data_galion[self.pos_galion] = data
            print(self.data_galion)

    def set_galion_b_data(self):
        self.do_parentConstraint(self.data_galion)

    def run(self):
        maya.cmds.currentTime(1001)

        all_assets   = maya.cmds.namespaceInfo('CHARS', ls=True)
        all_chars    = []

        self.attach_fusee('{0}:c_root_anim'.format(self.galion_b))


        for asset in all_assets:
            all_ids = maya.cmds.namespaceInfo(asset, ls=True)
            for id in all_ids:
                all_chars.append('{0}:ForAnim'.format(id))

        data_charParent = {}
        galion_isNotParent = False

        all_constraints = maya.cmds.listConnections(self.pos_galion, type='parentConstraint', d=True, s=False)
        todelete = []
        if all_constraints:
            all_constraints = list(set(all_constraints))
            for cstrt in all_constraints:
                data = self.get_constraint_info(cstrt)
                if not data['target'] == self.pos_galion:
                    if data['source'] == self.pos_galion:
                        data['source'] = self.pos_galion_b
                    data_charParent[data['target']] = data
                    todelete.append(cstrt)
            maya.cmds.delete(todelete)
        # for char in all_chars:
        #     parts   = char.split(':')
        #     pos_loc = '{0}:POS_{1}_LOC'.format(char, parts[1].upper())
        #     cstrt   = maya.cmds.listRelatives(pos_loc, c=True, type='parentConstraint')[0]
        #     data    = self.get_constraint_info(cstrt)
        #
        #     if not data['source'].startswith(self.galion):
        #         galion_isNotParent = True
        #     else:
        #         data['source'] = self.pos_galion_b
        #         data_charParent[pos_loc] = data
        #         maya.cmds.delete(cstrt)


        galion_isParented = {}
        galion_isNotParent = True
        if galion_isNotParent:
            cstrt = maya.cmds.listRelatives(self.pos_galion, c=True, type='parentConstraint')
            print('GALION', self.pos_galion,  cstrt)
            if cstrt:
                cstrt = cstrt[0]
                data = self.get_constraint_info(cstrt)
                print('data', data['source'], data['target'])
                galion_isParented[self.pos_galion_b] = data
                maya.cmds.delete(cstrt)


        if data_charParent:
            self.do_parentConstraint(data_charParent)

        if galion_isParented:
            new_target = self.pos_galion_b
            self.do_parentConstraint(galion_isParented)


        # COPY ANIM from galion to galion_b
        ctrl_galion = maya.cmds.ls('{0}:*_anim'.format(self.galion), type='transform')
        for anim in ctrl_galion:
            parts = anim.split(':')
            anim_galion_b = '{0}:{1}'.format(self.galion_b, parts[-1])
            do_copyKey = maya.cmds.copyKey(anim)
            if do_copyKey:
                maya.cmds.pasteKey(anim_galion_b)

        # UNLOAD GALION
        # self.unload_galion()