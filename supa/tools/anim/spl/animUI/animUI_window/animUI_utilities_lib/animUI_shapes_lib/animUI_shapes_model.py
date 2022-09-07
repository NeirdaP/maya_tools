import maya.cmds as cmds

class animUI_MyModel:
    def set_canvas(self, wid):
        self.canvas = wid

    def get_asset(self):
        ns = self.canvas.canvas.scene().get_asset()
        return ns

    def create_mirror(self, name_control, parameter, isFacial=False):
        name = name_control
        self.create_theShape(name, parameter, isFacial=isFacial)

        name = 'r' + name_control[1:]

        parameter['parent'] = parameter['parent_mirror']
        parameter['pos_x']  = parameter['global_width'] - (parameter['pos_x'] + parameter['size'][0])
        if 'color_bg' in list(parameter.keys()):
            if parameter['color_bg'] == 'blue':
                parameter['color_bg'] = 'firebrick'
        self.create_theShape(name, parameter, isFacial=isFacial)

    def create_theShape(self, name_control, parameter, isFacial=False):
        ns_facial = 'facial:'
        name = name_control
        if isFacial:
            name = ns_facial + name

        if cmds.objExists(self.get_asset() + name) or 'forceCreation' in list(parameter.keys()):
            type_control = parameter['type']
            lbl_shape    = parameter['label']
            size         = parameter['size']
            pos_x        = parameter['pos_x']
            pos_y        = parameter['pos_y']

            ctrl = parameter['parent'].add_item(type_control, name, {'label': lbl_shape})
            ctrl._set_scale(size[0] * 0.01, size[1] * 0.01)
            ctrl.setPos(pos_x, pos_y)
            ctrl.set_show_label(parameter['label_show'])
            ctrl.set_highlight_color('lime')


            if 'shape' in list(parameter.keys()):
                ctrl.set_shape(parameter['shape'])

            if type_control == 'animUI_MyControl_grp':
                if not 'color_border' in list(parameter.keys()):
                    ctrl.set_border_color('yellow')
                else:
                    ctrl.set_border_color(parameter['color_border'])
            else:
                if not 'color_bg' in list(parameter.keys()):
                    if name_control.startswith('l_'):
                        ctrl.set_bg_color('skyblue')
                    elif name_control.startswith('r_'):
                        ctrl.set_bg_color('hotpink')
                    else:
                        ctrl.set_bg_color('peachpuff')
                else:
                    ctrl.set_bg_color(parameter['color_bg'])
                ctrl.set_border_color('black')
                ctrl.set_highlight_width(12)

            if 'label_pos' in list(parameter.keys()):
                ctrl.set_label_pos(parameter['label_pos'][0], parameter['label_pos'][1])

            return ctrl
        else:
            return

    def pos_midFromLength(self, length):
        return - (length/2)

    def pos_fromMiddle(self, length, offset, pourcentage):
        middle = length / 2
        delta  = middle * pourcentage / 100
        pos    = middle + delta - (offset/2)
        return pos

    def get_num_chain(self, name):
        all   = cmds.ls(self.get_asset() + name + '*_anim', type='transform')
        return len(all)
    # --------------------------------------------------------------------------
    # --------------------------------------------------------------------------
    # --------------------------------------------------------------------------
    def create_customShapes(self, scene, all_controls, global_width = 100):
        num_raw   = 5

        clean_all = [obj for obj in all_controls if not '_tip_' in obj]
        num_all = len(clean_all)
        grp_custom = self.create_theShape('grp_custom',
                                 {'type': 'animUI_MyControl_grp', 'parent': scene, 'global_width': global_width, 'forceCreation':True,
                                  'size': [10, 10],
                                  'label': 'CUSTOM ALL', 'label_show': 1,
                                  'pos_x': -5, 'pos_y': 400})
        j = 0
        y = 150
        x = 0
        offset_x = 100

        down = 0
        other_controls = []
        for i in range(num_all):
            name = clean_all[i]
            if name.startswith('l_'):
                mirror_right = 'r' + name[1:]
                if not cmds.objExists(self.get_asset() + mirror_right):
                    other_controls.append(name)
                else:
                    if down == 5:
                        y = y + (15*10)
                        x = 0
                        down = 0

                    x = down*200 + offset_x
                    self.create_mirror(name,
                                       {'type': 'animUI_MyControl_select', 'parent': grp_custom, 'parent_mirror':grp_custom,'global_width': global_width,
                                       'size': [100, 100],
                                       'label': name, 'label_show': 1,
                                       'pos_x': x, 'pos_y': y})
                    down = down + 1
            elif name.startswith('r_'):
                mirror_left = 'l' + name[1:]
                if not cmds.objExists(self.get_asset() + mirror_left):
                    other_controls.append(name)
                else:
                    pass
            else:
                other_controls.append(name)
        offset_y =  y + 50
        new_y = offset_y
        new_x = offset_x
        off_x = 0
        for i in range(len(other_controls)):
            name = other_controls[i]
            if not name.startswith('l_') or not name.startswith('r_'):
                if i in range(0, num_all, num_raw) and not i < num_raw:
                    j = j + num_raw
                    new_x = offset_x
                    off_x = 0
                x = new_x + off_x
                off_x = off_x + 100 + offset_x

                y = (offset_y + 100) + (j*30)
                self.create_theShape(name,
                                     {'type': 'animUI_MyControl_select', 'parent': grp_custom, 'global_width': global_width, 'size': [100, 100],
                                      'label': name, 'label_show': 1, 'pos_x': x, 'pos_y': y})

        return grp_custom

    def get_body_controllers(self):
        body_ctrl = cmds.ls(self.get_asset() + '*_anim', type='transform')
        return body_ctrl
    def get_facial_controllers(self):
        facial_ctrl = cmds.ls('{0}facial:*anim'.format(self.get_asset()), type='transform')
        return facial_ctrl

    def create_asset(self, scene):
        all_controls_ns = self.get_body_controllers()
        facial_ctrl     = self.get_facial_controllers()
        all_controls    = []

        for obj in all_controls_ns:
            name = obj.replace(self.get_asset(), '')
            all_controls.append(name)

        global_width = 100
        grp_all      = self.create_all(scene, global_width)
        grp_head     = self.create_head(scene)
        grp_spine    = self.create_spine(scene)
        grp_arms, grp_legs = [], []

        # ARMS AND LEGS
        pos_arm  = 80
        num_arms = cmds.ls(self.get_asset() + 'l_arm*switch_anim')
        if len(num_arms) == 1:
            i = 0
            grp_arms = self.create_arm({'baseName': 'arm', 'grp_parent': scene, 'global_width': global_width, 'pos_y': pos_arm, 'num':'', 'num_total': len(num_arms)})
        else:
            for i in range(len(num_arms)):
                num = i+1
                grps = self.create_arm({'baseName': 'arm' + str(num), 'grp_parent': scene, 'global_width': global_width, 'pos_y': -20 + (i * 160),
                                            'num':i+1, 'num_total':len(num_arms)})
                grp_arms = grp_arms + grps

        pos_leg = pos_arm + 400
        num_legs = cmds.ls(self.get_asset() + 'l_leg*switch_anim')
        if len(num_legs) == 1:
            i = 0
            grp_legs = self.create_leg({'baseName': 'leg', 'grp_parent': scene, 'global_width': global_width, 'pos_y': pos_leg, 'num':'', 'num_total': len(num_legs)})
        else:
            for i in range(len(num_legs)):
                num  = i+1
                grps = self.create_leg({'baseName': 'leg' + str(num), 'grp_parent': scene, 'global_width': global_width, 'pos_y': -20 + (i * 160),
                                            'num':i+1, 'num_total':len(num_legs)})
                grp_legs = grp_legs + grps
        # FACIAL

        if facial_ctrl:
            grp_facial = self.create_facial(scene)

        # CUSTOM
        grp_custom = self.create_missing_shapes(scene, all_controls)

        # all_grps   = [grp_all, grp_head, grp_facial, grp_spine, grp_custom]
        # all_grps   = all_grps + grp_arms + grp_legs


    def create_all(self, parent, global_width):
        grp_all = self.create_theShape('grp_all',
                                       {'type': 'animUI_MyControl_grp', 'parent': parent, 'global_width': global_width, 'forceCreation':True,
                                        'size': [100, 10],
                                        'label': 'SELECT ALL', 'label_show': 1,
                                        'pos_x': -50, 'pos_y': 260})
        self.create_theShape('c_root_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_all, 'global_width': 40, 'size': [20, 100],
                              'label': 'root', 'label_show': 1,
                              'pos_x': self.pos_fromMiddle(global_width, 20, 0), 'pos_y': 150, 'color_bg': 'lime'})
        self.create_theShape('c_fly_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_all, 'global_width': 40, 'size': [20, 130],  'shape': 'FLY',
                              'label': 'FLY', 'label_show': 1,
                              'pos_x': self.pos_fromMiddle(global_width, 20, -12), 'pos_y': 280, 'color_bg': 'peachpuff'})
        self.create_theShape('c_traj_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_all, 'global_width': 40, 'size': [30, 200],
                              'label': 'traj', 'label_show': 1, 'shape': 'Arrow Cross',
                              'pos_x': self.pos_fromMiddle(global_width, 30, 12), 'pos_y': 500, 'color_bg': 'yellow'})
        self.create_theShape('c_position_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_all, 'global_width': 40, 'size': [20, 200],
                              'label': 'position', 'label_show': 1,
                              'pos_x': self.pos_fromMiddle(global_width, 20, 0), 'pos_y': 650, 'color_bg': 'lime'})
        return grp_all

    def create_head(self, parent):
        width = 100
        grp_head = self.create_theShape('grp_head',
                                        {'type': 'animUI_MyControl_grp', 'parent': parent, 'global_width': width, 'forceCreation': True,
                                         'size': [80, 10],
                                         'label': 'Head_ALL', 'label_show': 1, 'pos_x': -40, 'pos_y': -100})



        self.create_mirror('l_eye_offset_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_head, 'parent_mirror': grp_head,
                                'global_width': width, 'size': [25, 180], 'shape': 'Disk',
                                'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 20, 50), 'pos_y': 140})
        self.create_mirror('l_eye_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_head, 'parent_mirror': grp_head,
                                'global_width': width, 'size': [15, 100], 'shape': 'Disk',
                                'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 10, 50), 'pos_y': 380})

        self.create_mirror('l_ear_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_head, 'parent_mirror': grp_head,
                                'global_width': width, 'size': [20, 140],
                                'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 10, 110),
                                'pos_y': 360})
        self.create_theShape('c_ears_anim',
                               {'type': 'animUI_MyControl_select', 'parent': grp_head, 'parent_mirror': grp_head,
                                'global_width': width, 'size': [10, 140], 'color_bg': 'yellow',
                                'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 10, 170),
                                'pos_y': 360})

        self.create_theShape('c_eye_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_head, 'global_width': width,
                              'size': [35, 50],
                              'label': 'FK', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 35, 0), 'pos_y': 400,
                              'color_bg': 'yellow'})

        self.create_theShape('c_nose_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_head, 'global_width': width,
                              'size': [20, 150],
                              'label': 'FK', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 20, 0), 'pos_y': 600,
                              'color_bg': 'yellow'})

        self.create_theShape('c_head_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_head, 'global_width': 40, 'size': [60, 100],
                              'label': 'head', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 60, 0), 'pos_y': 800,
                              'color_bg': 'lime'})
        self.create_theShape('c_neck_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_head, 'global_width': 40, 'size': [80, 100],
                              'label': 'neck', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 80, 0), 'pos_y': 950,
                              'color_bg': 'lime'})

    def create_spine(self, parent):
        width = 100
        grp_spine = self.create_theShape('grp_spine',
                                         {'type': 'animUI_MyControl_grp', 'parent': parent, 'global_width': width,
                                          'forceCreation': True,
                                          'size': [width, 20],
                                          'label': 'Spine_ALL', 'label_show': 1,
                                          'pos_x': -50, 'pos_y': 80})
        posY_base = 180
        self.create_theShape('c_shoulders_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'shape': 'Arrow Cross',
                              'size': [60, 150],
                              'label': 'pelvis', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 30, 0),
                              'pos_y': posY_base, 'color_bg': 'yellow'})

        posY_base += 150
        positionY = posY_base
        self.create_theShape('c_spine_3_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'global_width': width,
                              'size': [30, 50],
                              'label': '  spine 1', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 30, -60), 'pos_y': positionY,
                              'color_bg': 'yellow'})
        positionY += 80
        self.create_theShape('c_spine_2_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'global_width': width,
                              'size': [30, 50],
                              'label': 'spine 2', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 30, -60), 'pos_y': positionY,
                              'color_bg': 'yellow'})
        positionY += 80
        self.create_theShape('c_spine_1_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'global_width': width,
                              'size': [30, 50],
                              'label': 'spine 2', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 30, -60), 'pos_y': positionY,
                              'color_bg': 'yellow'})

        positionY += 100
        self.create_theShape('c_pelvis_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_spine,
                              'size': [80, 60],
                              'label': 'pelvis', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 80, 0),
                              'pos_y': positionY, 'color_bg': 'yellow'})

        positionY = posY_base
        self.create_theShape('c_%s_ribbon1_first_anim' % 'spine',
                               {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'shape': 'Etoile',
                                'global_width': width, 'size': [15, 50],
                                'label': 'spine', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 0),
                                'pos_y': positionY})
        positionY += 80
        self.create_theShape('c_%s_ribbon1_mid_anim' % 'spine',
                               {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'shape': 'Etoile',
                                'global_width': width, 'size': [15, 50],
                                'label': 'spine', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 0),
                                'pos_y': positionY})
        self.create_theShape('c_%s_ribbon1_mid_ik_anim' % 'spine',
                             {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'shape': 'Etoile',
                              'global_width': width, 'size': [15, 50],
                              'label': 'spine', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 0),
                              'pos_y': positionY})
        positionY += 80
        self.create_theShape('c_%s_ribbon1_last_anim' % 'spine',
                               {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'shape': 'Etoile',
                                'global_width': width, 'size': [15, 50],
                                'label': 'spine', 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 0),
                                'pos_y': positionY})

        all = cmds.ls(self.get_asset() + 'c_%s_ribbon1_*_anim' % 'spine', type='transform')
        if not all:
            all = cmds.ls(self.get_asset() + 'c_%s_ribbon1_*_ik_anim' % 'spine', type='transform')

        if all:
            num_ctrl = len(all)
            for i in range(5):
                name_ctrl = all[i]
                posY = 45 * i + (posY_base+10)
                self.create_theShape(name_ctrl,
                                       {'type': 'animUI_MyControl_select', 'parent': grp_spine, 'shape': 'Disk',
                                        'global_width': width, 'size': [15, 20],
                                        'label': 'spine', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 20, 50), 'pos_y': posY})

        return grp_spine

    def create_arm(self, parameter):
        width = 100
        name  = parameter['baseName']
        num   = parameter['num']

        width_grp = 150
        posX_grp  = 150
        grp_L = self.create_theShape('grp_l_' + name,
                                     {'type': 'animUI_MyControl_grp', 'parent': parameter['grp_parent'],
                                      'forceCreation': True,
                                      'global_width': parameter['global_width'], 'size': [width_grp, 20],
                                      'label': 'l_%s_ALL' % name, 'label_show': 1,
                                      'pos_x': posX_grp, 'pos_y': parameter['pos_y'], 'color_border': 'blue'})
        grp_R = self.create_theShape('grp_r_' + name,
                                     {'type': 'animUI_MyControl_grp', 'parent': parameter['grp_parent'],
                                      'forceCreation': True,
                                      'global_width': parameter['global_width'], 'size': [width_grp, 20],
                                      'label': 'r_%s_ALL' % name, 'label_show': 1,
                                      'pos_x': -posX_grp - 120, 'pos_y': parameter['pos_y'], 'color_border': 'red'})

        self.create_mirror('l_clavicle%s_anim' % str(num),
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [20, 100],
                                'label': name, 'label_show': 1, 'pos_x': 0, 'pos_y': 120})
        self.create_mirror('l_arm%s_switch_anim' % str(num),
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [30, 100],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 30, 50),
                                'pos_y': 120})

        # ARM FK
        all = cmds.ls(self.get_asset() + 'l_%s_*_fk_anim' % parameter['baseName'], type='transform')
        num_ctrl = len(all)
        for i in range(num_ctrl):
            name_ctrl = 'l_%s_%s_fk_anim' % (parameter['baseName'], str(i + 1))
            posX = ((width+13*3) / num_ctrl) * i + (5)
            self.create_mirror(name_ctrl,
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                    'global_width': width, 'size': [5, 60],
                                    'label': name, 'label_show': 0, 'pos_x': posX, 'pos_y': 250})

        # ARM IK
        self.create_mirror('l_%s_ik_pv_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Disk',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 10),
                                'pos_y': 350})
        self.create_mirror('l_%s_ik_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [6, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 6, 100),
                                'pos_y': 350})
        self.create_mirror('l_%s_ik_offset_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [6, 60],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 6, 120),
                                'pos_y': 360})

        # RIBBON EXTREME AND MID
        self.create_mirror('l_%s_ribbon1_first_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, -90),
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon1_mid_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, -55),
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon1_last_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, -20),
                                'pos_y': 450})
        self.create_mirror('l_%s_mid0_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile', 'color_bg': 'white',
                                'global_width': width, 'size': [12, 85],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 12, 12),
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon2_first_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 20) + 10,
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon2_mid_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 55) + 10,
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon2_last_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 90) + 10,
                                'pos_y': 450})

        # RIBBON
        all = cmds.ls(self.get_asset() + 'l_%s_ribbon1_*_anim' % parameter['baseName'], type='transform')
        num_ctrl = len(all)
        for i in range(num_ctrl):
            name_ctrl = 'l_%s_ribbon1_%s_anim' % (parameter['baseName'], str(i + 1))
            posX = ((width / 1.5) / num_ctrl) * i + (2)
            self.create_mirror(name_ctrl,
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                    'shape': 'Disk',
                                    'global_width': width, 'size': [5, 60],
                                    'label': name, 'label_show': 0, 'pos_x': posX, 'pos_y': 550})
            name_ctrl = 'l_%s_ribbon2_%s_anim' % (parameter['baseName'], str(i + 1))
            posX = posX + (width / 2) + 5 + 10
            self.create_mirror(name_ctrl,
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                    'shape': 'Disk',
                                    'global_width': width, 'size': [5, 60],
                                    'label': name, 'label_show': 0, 'pos_x': posX, 'pos_y': 550})

        param_hand = {'name':parameter['baseName'], 'grp_parent':parameter['grp_parent'], 'global_width': parameter['global_width'], 'pos_y': parameter['pos_y']}
        arms_grps  = self.create_hand(width_grp, posX_grp, param_hand)
        return [grp_L, grp_R] + arms_grps

    def create_hand(self, width_grp_parent, posX_grp_parent, parameter):
        name_arm = parameter['name']
        name     = name_arm.replace('arm', 'hand')

        width_grp  = 80
        height_grp = 15
        posX_offset_grp = 50
        posY_grp   = parameter['pos_y'] + height_grp

        grp_L = self.create_theShape('grp_l_' + name,
                                     {'type': 'animUI_MyControl_grp', 'parent': parameter['grp_parent'],
                                      'forceCreation': True,
                                      'global_width': parameter['global_width'], 'size': [width_grp, height_grp],
                                      'label': 'l_%s_ALL' % name, 'label_show': 1,
                                      'pos_x': posX_grp_parent + width_grp_parent + posX_offset_grp, 'pos_y': posY_grp, 'color_border': 'blue'})
        grp_R = self.create_theShape('grp_r_' + name,
                                     {'type': 'animUI_MyControl_grp', 'parent': parameter['grp_parent'],
                                      'forceCreation': True,
                                      'global_width': parameter['global_width'], 'size': [width_grp, height_grp],
                                      'label': 'r_%s_ALL' % name, 'label_show': 1,
                                      'pos_x': -posX_grp_parent - width_grp_parent - posX_offset_grp*2, 'pos_y': posY_grp,
                                      'color_border': 'red'})

        self.create_mirror('l_fingers_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Disk',
                                'global_width': 100, 'size': [10, 500],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(100, 0, -100),
                                'pos_y': 120})

        inc = ''
        if len(name) > 4:
            inc = name[4:]

        fingers = ['Thumb', 'Index', 'Middle', 'Ring', 'Little']
        for i in range(len(fingers)):
            height = 50
            width  = 20
            posX_offset = 80
            posY   = 150 + i*(height + 40)
            if not i == 0:
                width = 30
                posY = 150 + i * (height + 40)

            self.create_mirror('l_metacarpal{0}{1}_1_anim'.format(fingers[i], inc),
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                    'global_width': 100, 'size': [10, 50],
                                    'label': name, 'label_show': 1,
                                    'pos_x': self.pos_fromMiddle(width, 5, posX_offset),
                                    'pos_y': posY})


            self.create_mirror('l_finger{0}{1}_{2}_anim'.format(fingers[i], inc, 1),
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                    'global_width': 100, 'size': [width, height],
                                    'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 0, 0 + posX_offset*2),
                                    'pos_y': posY})
            self.create_mirror('l_finger{0}{1}_{2}_anim'.format(fingers[i], inc, 2),
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                    'global_width': 100, 'size': [width, height],
                                    'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, -55, 50 + posX_offset*2),
                                    'pos_y': posY})
            self.create_mirror('l_finger{0}{1}_{2}_anim'.format(fingers[i], inc, 3),
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                    'global_width': 100, 'size': [width, height],
                                    'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, -105, 100 + posX_offset*2),
                                    'pos_y': posY})


        return [grp_L, grp_R]

    def create_leg(self, parameter):
        width = 100
        name  = parameter['baseName']
        leng  = parameter['num_total']
        num   = parameter['num']
        posX_grp = 150
        grp_L = self.create_theShape('grp_l_' + name,
                                     {'type': 'animUI_MyControl_grp', 'parent': parameter['grp_parent'], 'forceCreation': True,
                                      'global_width': parameter['global_width'], 'size': [150, 20],
                                      'label': 'l_%s_ALL' % name, 'label_show': 1,
                                      'pos_x': posX_grp, 'pos_y': parameter['pos_y'], 'color_border': 'blue'})
        grp_R = self.create_theShape('grp_r_' + name,
                                     {'type': 'animUI_MyControl_grp', 'parent': parameter['grp_parent'], 'forceCreation': True,
                                      'global_width': parameter['global_width'], 'size': [150, 20],
                                      'label': 'r_%s_ALL' % name, 'label_show': 1,
                                      'pos_x': -posX_grp - (120), 'pos_y': parameter['pos_y'], 'color_border': 'red'})

        self.create_mirror('l_hip%s_anim' % str(num),
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [20, 100],
                                'label': name, 'label_show': 1, 'pos_x': 0, 'pos_y': 120})
        self.create_mirror('l_leg%s_switch_anim' % str(num),
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [30, 100],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 30, 50), 'pos_y': 120})

        # LEG FK
        all = cmds.ls(self.get_asset() + 'l_%s_*_fk_anim' % parameter['baseName'], type='transform')
        num_ctrl = len(all)
        for i in range(num_ctrl):
            name_ctrl = 'l_%s_%s_fk_anim' % (parameter['baseName'], str(i + 1))
            posX      = ((width + 13 * 3) / num_ctrl) * i + (5)
            self.create_mirror(name_ctrl,
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R, 'global_width': width, 'size': [5, 60],
                                'label': name, 'label_show': 0, 'pos_x': posX, 'pos_y': 250})


        # FOOT FK
        self.create_mirror('l_foot%s_fk_anim' % str(num),
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [5, 60],
                                'label': name, 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 5, 130), 'pos_y': 250})
        self.create_mirror('l_toes%s_fk_anim' % str(num),
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [5, 60],
                                'label': name, 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 5, 150),
                                'pos_y': 250})

        # LEG / FOOT IK
        self.create_mirror('l_%s_ik_pv_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R, 'shape': 'Disk',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 6), 'pos_y': 350})
        self.create_mirror('l_foot%s_ik_anim' % str(num),
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [6, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 6, 100), 'pos_y': 350})
        self.create_mirror('l_%s_ik_offset_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [6, 60],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 6, 130), 'pos_y': 360})
        self.create_mirror('l_%s_ik_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'global_width': width, 'size': [6, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 6, 150), 'pos_y': 350})


        # RIBBON EXTREME AND MID
        self.create_mirror('l_%s_ribbon1_first_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R, 'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, -90),
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon1_mid_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, -55),
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon1_last_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, -20),
                                'pos_y': 450})
        self.create_mirror('l_%s_mid0_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,
                                'shape': 'Etoile', 'color_bg':'white',
                                'global_width': width, 'size': [12, 85],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 12, 12),
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon2_first_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 20)+10,
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon2_mid_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 55)+10,
                                'pos_y': 450})
        self.create_mirror('l_%s_ribbon2_last_anim' % name,
                           {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R,'shape': 'Etoile',
                                'global_width': width, 'size': [10, 80],
                                'label': name, 'label_show': 1, 'pos_x': self.pos_fromMiddle(width, 10, 90)+10,
                                'pos_y': 450})


        # RIBBON
        all = cmds.ls(self.get_asset() + 'l_%s_ribbon1_*_anim' % parameter['baseName'], type='transform')
        num_ctrl = len(all)
        for i in range(num_ctrl):
            name_ctrl = 'l_%s_ribbon1_%s_anim' % (parameter['baseName'], str(i + 1))
            posX      = ((width/1.5) / num_ctrl) * i + (2)
            self.create_mirror(name_ctrl,
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R, 'shape': 'Disk',
                                    'global_width': width, 'size': [5, 60],
                                    'label': name, 'label_show': 0, 'pos_x': posX, 'pos_y': 550})
            name_ctrl = 'l_%s_ribbon2_%s_anim' % (parameter['baseName'], str(i + 1))
            posX = posX + (width/2)  +  5 + 10
            self.create_mirror(name_ctrl,
                               {'type': 'animUI_MyControl_select', 'parent': grp_L, 'parent_mirror': grp_R, 'shape': 'Disk',
                                    'global_width': width, 'size': [5, 60],
                                    'label': name, 'label_show': 0, 'pos_x': posX, 'pos_y': 550})

        return [grp_L, grp_R]

    def create_facial(self, parent):
        width = 100
        grp_facial = self.create_theShape('grp_facial',
                                        {'type': 'animUI_MyControl_grp', 'parent': parent, 'global_width': width,
                                         'forceCreation': True,
                                         'size': [80, 10],
                                         'label': 'Facial_ALL', 'label_show': 1, 'pos_x': 250, 'pos_y': -250})
        #
        posY_base = 250
        posY = posY_base

        # EYEBROW
        posX = 100
        self.create_theShape('c_brows_global_jnt_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial,
                              'global_width': width, 'size': [30, 150], 'color_bg': 'yellow',
                              'label': 'eye', 'label_show': 0, 'pos_x':self.pos_fromMiddle(width, 30, 0),
                              'pos_y': posY}, isFacial=True)
        self.create_mirror('l_brows_jnt_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [40, 180], 'color_bg': 'blue',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 0, posX),
                            'pos_y': posY}, isFacial=True)
        posY += 27
        self.create_mirror('l_brows_mid_jnt_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [20, 120],
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, -20, posX),
                            'pos_y': posY}, isFacial=True)
        posY += 220
        self.create_mirror('l_brows_all_clstr_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [80, 50],
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 40, posX),
                            'pos_y': posY}, isFacial=True)
        posY += 100
        posX = 125
        self.create_mirror('l_brows_in_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial, 'shape': 'Disk',
                            'global_width': width, 'size': [25, 180], 'color_bg':'blue',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 40, posX),
                            'pos_y': posY}, isFacial=True)
        posX_add = 70
        self.create_mirror('l_brows_ext_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial, 'shape': 'Disk',
                            'global_width': width, 'size': [25, 180], 'color_bg': 'blue',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 40, posX+posX_add),
                            'pos_y': posY}, isFacial=True)

        posY += 50
        posX = posX - posX_add
        for i in reversed(list(range(1,5))):
            name = 'l_brows_micro_news_{0}_anim'.format(i)
            width_wid = 15
            posX_wid  = -45 + (i*posX_add)
            self.create_mirror(name,
                               {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                                'global_width': width, 'size': [width_wid, 80],
                                'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 0, posX_wid),
                                'pos_y': posY}, isFacial=True)
        # EYES / EYELIDS
        posX = 80
        posY += 240
        self.create_mirror('l_lid_up_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [50, 90], 'shape': 'Disk',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 25, posX),
                            'pos_y': posY}, isFacial=True)
        posY += 50
        self.create_theShape('l_eye_all_jnt_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'shape': 'Etoile',
                              'global_width': width, 'size': [70, 410], 'color_bg': 'blue',
                              'label': 'eye', 'label_show': 0, 'pos_x': 82,
                              'pos_y': posY}, isFacial=True)
        self.create_theShape('r_eye_all_jnt_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'shape': 'Etoile',
                              'global_width': width, 'size': [70, 410], 'color_bg': 'firebrick',
                              'label': 'eye', 'label_show': 0, 'pos_x': -23,
                              'pos_y': posY}, isFacial=True)
        posY += 145
        self.create_mirror('l_lid_global_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                                'global_width': width, 'size': [25, 180], 'shape': 'Disk',
                                'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 0, posX),
                                'pos_y': posY}, isFacial=True)
        posY += 300
        self.create_mirror('l_lid_dn_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [50, 90], 'shape': 'Disk',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 25, posX),
                            'pos_y': posY}, isFacial=True)
        # JOUES
        posY += 100
        self.create_mirror('l_sculpt_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [40, 280], 'shape': 'Disk',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 0, 230),
                            'pos_y': posY}, isFacial=True)
        # Bouche
        ### MAIN
        posX = 325#-25
        posY_inter = posY
        posY = posY_inter + 380
        self.create_theShape('c_mouth_up_all_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [15, 100], 'shape': 'Etoile', 'color_bg': 'yellow',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, -20, posX),
                            'pos_y': posY}, isFacial=True)
        posY += 70
        self.create_theShape('c_mouth_all_jnt_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'shape': 'Etoile',
                              'global_width': width, 'size': [80, 450], 'color_bg': 'yellow',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 22, posX),
                              'pos_y': posY}, isFacial=True)
        posY += 170
        self.create_theShape('c_mouth_ctrl_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [30, 200], 'color_bg': 'white',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 5, posX),
                            'pos_y': posY}, isFacial=True)
        self.create_theShape('c_int_mouth_ctrl_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                              'global_width': width, 'size': [15, 120], 'color_bg': 'yellow',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, -10, posX),
                              'pos_y': posY+25}, isFacial=True)
        self.create_theShape('l_mouth_corner_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                              'global_width': width, 'size': [25, 140], 'shape': 'Disk', 'color_bg':'blue',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, -95, posX),
                              'pos_y': posY + 35}, isFacial=True)
        self.create_theShape('r_mouth_corner_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                              'global_width': width, 'size': [25, 140], 'shape': 'Disk', 'color_bg':'firebrick',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 100, posX),
                              'pos_y': posY + 35}, isFacial=True)
        self.create_theShape('l_mouth_all_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                              'global_width': width, 'size': [15, 100], 'shape': 'Etoile',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, -110, posX),
                              'pos_y': posY + 40}, isFacial=True)
        self.create_theShape('r_mouth_all_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                              'global_width': width, 'size': [15, 100], 'shape': 'Etoile',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 85, posX),
                              'pos_y': posY + 40}, isFacial=True)
        posY += 340
        self.create_theShape('c_mouth_dn_all_anim',
                           {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                            'global_width': width, 'size': [15, 100], 'shape': 'Etoile', 'color_bg': 'yellow',
                            'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, -20, posX),
                            'pos_y': posY}, isFacial=True)
        ### SECONDARY
        posY = posY_inter + 100
        posX_wid = -10
        for level in ['up', 'dn']:
            posY += 150
            self.create_theShape('r_{0}_micro_lips_clstr_anim'.format(level),
                                 {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                                  'global_width': width, 'size': [15, 100], 'color_bg': 'firebrick',
                                  'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 50, posX_wid),
                                  'pos_y': posY}, isFacial=True)
            self.create_theShape('c_{0}_micro_lips_mid_clstr_anim'.format(level),
                                 {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                                  'global_width': width, 'size': [15, 100],  'color_bg': 'yellow',
                                  'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 0, posX_wid),
                                  'pos_y': posY}, isFacial=True)
            self.create_theShape('l_{0}_micro_lips_clstr_anim'.format(level),
                                 {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                                  'global_width': width, 'size': [15, 100], 'color_bg': 'blue',
                                  'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, -50, posX_wid),
                                  'pos_y': posY}, isFacial=True)
        ### TERTIARY
        posY += 100
        posX_wid = -15
        for level in ['up', 'dn']:
            posY += 170
            self.create_micro_facial({'name': 'r_micro_{0}_2_anim'.format(level),   'posX': posX_wid, 'posX_offset': 100,  'color_bg': 'firebrick', 'width': width, 'posY': posY,    'parent': grp_facial})
            self.create_micro_facial({'name': 'r_micro_{0}_1_anim'.format(level),   'posX': posX_wid, 'posX_offset': 50,   'color_bg': 'firebrick', 'width': width, 'posY': posY,    'parent': grp_facial})
            self.create_micro_facial({'name': 'c_micro_{0}_mid_anim'.format(level), 'posX': posX_wid, 'posX_offset': 0,    'color_bg': 'yellow',    'width':width,  'posY': posY,    'parent':grp_facial})
            self.create_micro_facial({'name': 'l_micro_{0}_1_anim'.format(level),   'posX': posX_wid, 'posX_offset': -50,  'color_bg': 'blue',      'width': width, 'posY': posY,    'parent': grp_facial})
            self.create_micro_facial({'name': 'l_micro_{0}_2_anim'.format(level),   'posX': posX_wid, 'posX_offset': -100, 'color_bg': 'blue',      'width': width, 'posY': posY,    'parent': grp_facial})
        self.create_micro_facial(    {'name': 'r_micro_corner_anim',                'posX': posX_wid, 'posX_offset': 150,  'color_bg': 'firebrick', 'width': width, 'posY': posY-85, 'parent': grp_facial})
        self.create_micro_facial(    {'name': 'l_micro_corner_anim',                'posX': posX_wid, 'posX_offset': -150, 'color_bg': 'blue',      'width': width, 'posY': posY-85, 'parent': grp_facial})

        # DENTS
        posX = - 215 - 100
        posY = posY_inter + 500
        self.create_theShape('c_teeth_up_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                              'global_width': width, 'size': [50, 90], 'color_bg': 'yellow',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 25, posX),
                              'pos_y': posY}, isFacial=True)
        self.create_theShape('c_teeth_dn_anim',
                             {'type': 'animUI_MyControl_select', 'parent': grp_facial, 'parent_mirror': grp_facial,
                              'global_width': width, 'size': [50, 90], 'color_bg': 'yellow',
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(width, 25, posX),
                              'pos_y': posY+150}, isFacial=True)

        return grp_facial

    def create_micro_facial(self, parameters):
        name = parameters['name']
        posX, posY = parameters['posX'], parameters['posY']
        self.create_theShape(name,
                             {'type': 'animUI_MyControl_select', 'parent': parameters['parent'], 'shape': 'Disk',
                              'global_width': parameters['width'], 'size': [22, 150], 'color_bg': parameters['color_bg'],
                              'label': 'eye', 'label_show': 0, 'pos_x': self.pos_fromMiddle(parameters['width'], parameters['posX_offset'], posX),
                              'pos_y': posY}, isFacial=True)

        name = name.replace('micro', 'micro_micro')
        posX += 10
        posY += 25
        self.create_theShape(name,
                             {'type': 'animUI_MyControl_select', 'parent': parameters['parent'],
                              'global_width': parameters['width'], 'size': [12, 90],
                              'label': 'eye', 'label_show': 0, 'shape': 'Disk',
                              'pos_x': self.pos_fromMiddle(parameters['width'], parameters['posX_offset'], posX),
                              'pos_y': posY}, isFacial=True)

    # --------------------------------------------------------------------------
    # --------------------------------------------------------------------------
    # --------------------------------------------------------------------------
    def get_all_grpsShapes(self, scene):
        children_root = scene._root.control_items()
        shapes        = []
        for obj in children_root:
            if obj.item_type_name() == 'animUI_MyControl_grp':
                shapes.append(obj)
        return shapes
    def get_itemFromGrp(self, grp):
        all_obj = grp._child_controls
        all_items = []
        for obj in all_obj:
            if obj.item_type_name() == 'animUI_MyControl_select':
                all_items.append(obj)
        return all_items
    def get_all_shapes(self, scene):
        children_root = scene._root.control_items()
        shapes_ex = []
        for obj in children_root:
            if obj.item_type_name() == 'animUI_MyControl_select':
                shapes_ex.append(obj)
            else:
                # all_items = obj._child_controls
                # for item in all_items:
                #     if item.item_type_name() == 'animUI_MyControl_select':
                #         shapes_ex.append(item)
                shapes_ex += self.get_itemFromGrp(obj)
        return shapes_ex

    def create_missing_shapes(self, scene, custom_ctrl):
        shapes_ex  = self.get_all_shapes(scene)
        for item in shapes_ex:
            self.remove_ifAnimNotExists(scene, item)
            try:
                custom_ctrl.remove(item._control_id)
            except:
                pass
        grp_custom = self.create_customShapes(scene, custom_ctrl)
        return grp_custom
    def remove_ifAnimNotExists(self,scene, item):
        ns = self.get_asset()
        if not cmds.objExists(ns + item._control_id):
            print('REMOVE OBJECT : ', item._control_id)
            scene.removeItem(item)

    # --------------------------------------------------------------------------
    # --------------------------------------------------------------------------
    # --------------------------------------------------------------------------
    def create_customCtrl(self, *args):
        parent, name, lbl = (x for x in args)
        width = 100
        ctrl  = self.create_theShape(name,
                           {'type' : 'animUI_MyControl_select', 'parent': parent, 'global_width': width,
                            'size' : [100, 100], 'forceCreation':True,
                            'label': lbl, 'label_show': 1, 'pos_x': -50, 'pos_y': 0})
        ctrl.z_up()
        return ctrl

    def create_customGrp(self, *args):
        parent, name, lbl, chldn = (x for x in args)
        width = 100
        size  = 20
        if not name in chldn:
            grp   = self.create_theShape(name,
                                        {'type': 'animUI_MyControl_grp', 'parent': parent, 'global_width': width,
                                         'size': [size, size], 'forceCreation': True,
                                         'label': lbl, 'label_show': 1, 'pos_x': -(size/2), 'pos_y': 0})
            grp.z_up()
            return grp
        else:
            return False

    def create_customGrpCtrl(self, *args):
        parent, is_grp, controls, chldn = (x for x in args)
        width = 100
        num_raw = 4
        num_all = len(controls)
        x = 0
        y = 0
        j = 0
        size = 20
        if is_grp:
            size   = 100

        offsetX = size / 2
        offsetY = size * 2

        for i in range(len(controls)):
            name = controls[i]
            if i in range(0, num_all, num_raw) and not i < num_raw:
                j = j + num_raw
                y = 0
            x = j * offsetX
            y = y + offsetY
            if not name in chldn:
                ctrl = self.create_theShape(  name,
                                             {'type': 'animUI_MyControl_custom', 'parent': parent, 'global_width': width, 'forceCreation':True,
                                              'size': [size, size],
                                              'label': name, 'label_show': 1,
                                              'pos_x': x, 'pos_y': y})
                ctrl.z_up()