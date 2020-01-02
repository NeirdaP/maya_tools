#!/usr/bin/python
# -*- coding: latin-1 -*-

import maya.cmds as mc
import math
import query_axis_class


class SoftIkGenerator(object):
    def __init__(self):

        self.axis_data = query_axis_class.QueryAxis()

        self.ik_handle = []
        self.ik_anim = []
        self.ik_joints = []
        self.prefix = None
        self.jntAxe_toUse = None
        self.world_up_axis = None
        self.switch_stretch_value_blendColor = []

    def create(self, world_up_axis=None, ik_handle=None, ik_anim=None):
        mc.undoInfo(ock=True)

        self.ik_handle = ik_handle
        self.ik_anim = ik_anim
        self.world_up_axis = world_up_axis
        if self.world_up_axis == '-X':
            self.world_up_axis = 'X'
        if self.world_up_axis == '-Y':
            self.world_up_axis = 'Y'
        if self.world_up_axis == '-Z':
            self.world_up_axis = 'Z'

        if self.ik_handle == '' or self.ik_handle is None:
            print "Error: ik_handle is empty ('%s'),\
             you should specify a ik_handle to use." % self.ik_handle
            return
        if self.ik_anim == '' or self.ik_anim is None:
            print "Error: ik_anim is empty ('%s'),\
             you should specify a ik_anim to use." % self.ik_anim
            return
        if self.world_up_axis == '' or self.world_up_axis is None:
            print "Error: world_up_axis is empty ('%s'),\
             you should specify a world_up_axis to use." % self.world_up_axis
            return

        splitted_name = self.ik_handle.split('_')[:2]
        self.prefix = '_'.join(splitted_name)
        print 'prefix to use is: {}'.format(self.prefix)

        # find connection from ikHandle
        first_joint = mc.listConnections(self.ik_handle + '.startJoint')[0]
        end_effector = mc.listConnections(self.ik_handle + '.endEffector')[0]
        last_joint = mc.listConnections(end_effector, d=0, s=1)[0]

        print 'first_joint is: {}'.format(first_joint)
        print 'end_effector is: {}'.format(end_effector)
        print 'last_joint is: {}'.format(last_joint)
        # select ik joints & list them
        mc.select(first_joint, hi=1)
        mc.select(last_joint, hi=1, d=1)
        mc.select(end_effector, d=1)
        mc.select(last_joint, tgl=1)

        self.ik_joints = mc.ls(sl=1)
        print 'ik_joints are: {}'.format(self.ik_joints)
        middle_joints = self.ik_joints
        middle_joints.pop(0)
        middle_joints.pop(-1)
        print 'middle joints are: {}'.format(middle_joints)
        middle_joints_nbr = len(middle_joints)

        # find position of joints
        first_pos = mc.xform(first_joint, q=1, ws=1, t=1)
        last_pos = mc.xform(last_joint, q=1, ws=1, t=1)
        print 'fist joint position is: {}'.format(first_pos)
        print 'last joint position is: {}'.format(last_pos)

        # find primary axis
        jntAxe = self.axis_data.query_primaryAxis(self.ik_joints[-1])

        if jntAxe == 0:
            self.jntAxe_toUse = "x"
        elif jntAxe == 1:
            self.jntAxe_toUse = "y"
        elif jntAxe == 2:
            self.jntAxe_toUse = "z"
        else:
            print 'error: no translate to use'
            return

        print "joint primary axe is {}".format(self.jntAxe_toUse)

        # calculate sum of bone's lengths
        total_member_len = 0
        if middle_joints_nbr > 1:
            for joint in middle_joints:
                len_seg = mc.getAttr(joint + '.t{}'.format(self.jntAxe_toUse))
                len_seg = math.fabs(len_seg)
                print "len_seg is {}".format(len_seg)
                total_member_len += len_seg
        else:
            len_seg = mc.getAttr(
                middle_joints[0] + '.t{}'.format(self.jntAxe_toUse))
            len_seg = math.fabs(len_seg)
            print "len_seg is {}".format(len_seg)
            total_member_len += len_seg

        len_last_seg = mc.getAttr(
            last_joint + '.t{}'.format(self.jntAxe_toUse))
        len_last_seg = math.fabs(len_last_seg)
        print "len_last_seg is {}".format(len_last_seg)
        total_member_len += len_last_seg
        print "total member length is {}".format(total_member_len)
        if total_member_len < 0 or total_member_len == 0:
            raise RuntimeError(
                "Can't use in futur 0 or negative values for member len.")

        # get the distance from 0 to the ikHandle
        # up axis options
        gPoint = (0, 0, 0)
        if self.world_up_axis == 'X':
            gPoint = (0, last_pos[1], last_pos[2])
        if self.world_up_axis == 'Y':
            gPoint = (last_pos[0], 0, last_pos[2])
        if self.world_up_axis == 'Z':
            gPoint = (last_pos[0], last_pos[1], 0)

        defPos_x = last_pos[0] - gPoint[0]
        defPos_y = last_pos[1] - gPoint[1]
        defPos_z = last_pos[2] - gPoint[2]
        defPos_v = [defPos_x, defPos_y, defPos_z]
        defPos = math.sqrt(
            pow(defPos_v[0], 2) + pow(defPos_v[1], 2) + pow(defPos_v[2], 2))

        if((self.world_up_axis == 'X') and (last_pos[0] < 0)):
            defPos = defPos * -1
        if((self.world_up_axis == 'Y') and (last_pos[1] < 0)):
            defPos = defPos * -1
        if((self.world_up_axis == 'Z') and (last_pos[2] < 0)):
            defPos = defPos * -1

        # create distance system
        start_dist_loc = mc.spaceLocator(
            n='{}_start_soft_dist_loc'.format(self.prefix),
            p=[first_pos[0], first_pos[1], first_pos[2]])
        # mc.xform(start_dist_loc, cp=1)
        end_dist_loc = mc.spaceLocator(
            n='{}_end_soft_dist_loc'.format(self.prefix),
            p=[last_pos[0], last_pos[1], last_pos[2]])
        soft_distance_dim = mc.distanceDimension(
            sp=(first_pos[0], first_pos[1], first_pos[2]),
            ep=(last_pos[0], last_pos[1], last_pos[2]))
        soft_distance_dim = mc.listRelatives(soft_distance_dim, parent=True)
        print 'distance dim for soft ik is: {}'.format(soft_distance_dim)
        soft_distance_dim = mc.rename(
            soft_distance_dim,
            '{}_softIk_distDim'.format(self.prefix))

        mc.parentConstraint(self.ik_anim, end_dist_loc, mo=1)
        mc.pointConstraint(first_joint, start_dist_loc, mo=1)

        # add attributes on ik anim
        mc.addAttr(
            self.ik_anim,
            ln='soft_ik',
            nn='---------------',
            at="enum",
            en='soft_ik',
            k=1)
        mc.setAttr(
            self.ik_anim + '.soft_ik', lock=1)
        mc.addAttr(
            self.ik_anim,
            ln='distSoft',
            at="double",
            min=0.001, max=2, dv=0.001)
        mc.addAttr(
            self.ik_anim,
            ln='softIK',
            at="double",
            min=0, max=20, dv=0,
            k=1)
        mc.setDrivenKeyframe(
            self.ik_anim,
            at='.distSoft',
            cd=self.ik_anim + '.softIK',
            v=0.001, dv=0)
        mc.setDrivenKeyframe(
            self.ik_anim,
            at='.distSoft',
            cd=self.ik_anim + '.softIK',
            v=2, dv=20)
        mc.setAttr('{}.distSoft'.format(self.ik_anim), lock=1)

        # create different nodes to use
        distA_pma = mc.createNode(
            'plusMinusAverage', n='{}_distA_pma'.format(self.prefix))
        mc.setAttr('{}.operation'.format(distA_pma), 2)
        mc.setAttr('{}.input1D[0]'.format(distA_pma), total_member_len)

        dist_minus_distA_pma = mc.createNode(
            'plusMinusAverage',
            n='{}_dist_minus_distA_pma'.format(self.prefix))
        mc.setAttr('{}.operation'.format(dist_minus_distA_pma), 2)

        minus_pow_e_pma = mc.createNode(
            'plusMinusAverage', n='{}_one_minus_pow_e_pma'.format(self.prefix))
        mc.setAttr('{}.operation'.format(minus_pow_e_pma), 2)
        mc.setAttr('{}.input1D[0]'.format(minus_pow_e_pma), 1)

        plus_distA_pma = mc.createNode(
            'plusMinusAverage', n='{}_plus_distA_pma'.format(self.prefix))
        mc.setAttr('{}.operation'.format(plus_distA_pma), 1)

        dist_diff_pma = mc.createNode(
            'plusMinusAverage', n='{}_dist_diff_pma'.format(self.prefix))
        mc.setAttr('{}.operation'.format(dist_diff_pma), 2)

        defaultPos_pma = mc.createNode(
            'plusMinusAverage', n='{}_defaultPos_pma'.format(self.prefix))
        mc.setAttr('{}.operation'.format(defaultPos_pma), 2)
        mc.setAttr('{}.input1D[0]'.format(defaultPos_pma), defPos)
        if((self.world_up_axis == 'X') and (defPos > 0)):
            mc.setAttr('{}.operation'.format(defaultPos_pma), 1)
        if(self.world_up_axis == 'Y'):
            mc.setAttr('{}.operation'.format(defaultPos_pma), 2)
        if((self.world_up_axis == 'Z') and (defPos < 0)):
            mc.setAttr('{}.operation'.format(defaultPos_pma), 1)

        negate_dist_minus_md = mc.createNode(
            'multiplyDivide', n='{}_negate_dist_minus_md'.format(self.prefix))
        mc.setAttr('{}.operation'.format(negate_dist_minus_md), 1)
        mc.setAttr('{}.input2X'.format(negate_dist_minus_md), -1)

        divBy_distSoft_md = mc.createNode(
            'multiplyDivide', n='{}_divBy_distSoft_md'.format(self.prefix))
        mc.setAttr('{}.operation'.format(divBy_distSoft_md), 2)

        pow_e_md = mc.createNode(
            'multiplyDivide', n='{}_pow_e_md'.format(self.prefix))
        mc.setAttr('{}.operation'.format(pow_e_md), 3)
        mc.setAttr('{}.input1X'.format(pow_e_md), 2.718281828)

        times_distSoft_md = mc.createNode(
            'multiplyDivide', n='{}_times_distSoft_md'.format(self.prefix))
        mc.setAttr('{}.operation'.format(times_distSoft_md), 1)

        ik_soft_cond = mc.createNode(
            'condition', n='{}_ik_soft_cond'.format(self.prefix))
        mc.setAttr('{}.operation'.format(ik_soft_cond), 5)

        soft_ratio_md = mc.createNode(
            'multiplyDivide', n='{}_soft_ratio_md'.format(self.prefix))
        mc.setAttr('{}.operation'.format(soft_ratio_md), 2)

        self.switch_stretch_value_blendColor = mc.createNode(
            'blendColors', n='{}_switch_stretch_value_blendColors'.format(
                self.prefix))
        mc.setAttr('{}.color2R'.format(
            self.switch_stretch_value_blendColor), 1)

        switch_stretch_soft_blendColor = mc.createNode(
            'blendColors', n='{}_switch_stretch_soft_blendColors'.format(
                self.prefix))
        mc.setAttr('{}.color1R'.format(switch_stretch_soft_blendColor), defPos)

        # connect nodes
        mc.connectAttr(
            '{}.distSoft'.format(self.ik_anim),
            '{}.input1D[1]'.format(distA_pma))
        mc.connectAttr(
            '{}.distSoft'.format(self.ik_anim),
            '{}.input2X'.format(times_distSoft_md))
        mc.connectAttr(
            '{}.distSoft'.format(self.ik_anim),
            '{}.input2X'.format(divBy_distSoft_md))
        mc.connectAttr(
            '{}.stretch'.format(self.ik_anim),
            '{}.blender'.format(switch_stretch_soft_blendColor))
        mc.connectAttr(
            '{}.stretch'.format(self.ik_anim),
            '{}.blender'.format(self.switch_stretch_value_blendColor))

        mc.connectAttr(
            '{}.distance'.format(soft_distance_dim),
            '{}.input1D[0]'.format(dist_minus_distA_pma))
        mc.connectAttr(
            '{}.distance'.format(soft_distance_dim),
            '{}.colorIfFalseR'.format(ik_soft_cond))
        mc.connectAttr(
            '{}.distance'.format(soft_distance_dim),
            '{}.secondTerm'.format(ik_soft_cond))
        mc.connectAttr(
            '{}.distance'.format(soft_distance_dim),
            '{}.input1D[1]'.format(dist_diff_pma))
        mc.connectAttr(
            '{}.distance'.format(soft_distance_dim),
            '{}.input1X'.format(soft_ratio_md))

        mc.connectAttr(
            '{}.output1D'.format(distA_pma),
            '{}.input1D[1]'.format(dist_minus_distA_pma))
        mc.connectAttr(
            '{}.output1D'.format(distA_pma),
            '{}.input1D[1]'.format(plus_distA_pma))
        mc.connectAttr(
            '{}.output1D'.format(distA_pma),
            '{}.firstTerm'.format(ik_soft_cond))

        mc.connectAttr(
            '{}.output1D'.format(dist_minus_distA_pma),
            '{}.input1X'.format(negate_dist_minus_md))

        mc.connectAttr(
            '{}.outputX'.format(negate_dist_minus_md),
            '{}.input1X'.format(divBy_distSoft_md))

        mc.connectAttr(
            '{}.outputX'.format(divBy_distSoft_md),
            '{}.input2X'.format(pow_e_md))

        mc.connectAttr(
            '{}.outputX'.format(pow_e_md),
            '{}.input1D[1]'.format(minus_pow_e_pma))

        mc.connectAttr(
            '{}.output1D'.format(minus_pow_e_pma),
            '{}.input1X'.format(times_distSoft_md))

        mc.connectAttr(
            '{}.outputX'.format(times_distSoft_md),
            '{}.input1D[0]'.format(plus_distA_pma))

        mc.connectAttr(
            '{}.output1D'.format(plus_distA_pma),
            '{}.colorIfTrueR'.format(ik_soft_cond))

        mc.connectAttr(
            '{}.outColorR'.format(ik_soft_cond),
            '{}.input1D[0]'.format(dist_diff_pma))
        mc.connectAttr(
            '{}.outColorR'.format(ik_soft_cond),
            '{}.input2X'.format(soft_ratio_md))

        mc.connectAttr(
            '{}.output1D'.format(dist_diff_pma),
            '{}.input1D[1]'.format(defaultPos_pma))

        mc.connectAttr(
            '{}.output1D'.format(defaultPos_pma),
            '{}.color2R'.format(switch_stretch_soft_blendColor))

        mc.connectAttr(
            '{}.outputX'.format(soft_ratio_md),
            '{}.color1R'.format(self.switch_stretch_value_blendColor))

        mc.connectAttr(
            '{}.outputR'.format(switch_stretch_soft_blendColor),
            '{}.translate{}'.format(self.ik_handle, self.world_up_axis))

        # clean scene
        soft_system_grp = mc.group(
            empty=True,
            name='{}_softIK_system_grp'.format(self.prefix))

        mc.parent(
            start_dist_loc, end_dist_loc, soft_distance_dim, soft_system_grp)

        mc.undoInfo(cck=True)

        return soft_system_grp

    def connect_soft_to_stretch(self):
        mc.undoInfo(ock=True)
        first_joint_connections = mc.listConnections(
            '{}.s{}'.format(self.ik_joints[0], self.jntAxe_toUse), d=0, s=1)
        print 'first joint connections are: {}'.format(first_joint_connections)

        md_stretch_node = mc.listConnections(
            '{}.color1R'.format(first_joint_connections[0]), d=0, s=1)
        print 'first joint connections are: {}'.format(md_stretch_node)

        # ########just disconnect version
        # mc.disconnectAttr(
        #     '{}.outputX'.format(md_stretch_node[0]),
        #     '{}.color1R'.format(first_joint_connections[0]))

        mc.delete(md_stretch_node)

        mc.connectAttr(
            '{}.outputR'.format(self.switch_stretch_value_blendColor),
            '{}.color1R'.format(first_joint_connections[0]))

        mc.undoInfo(cck=True)
