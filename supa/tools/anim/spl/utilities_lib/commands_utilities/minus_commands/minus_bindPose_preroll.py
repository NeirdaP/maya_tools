import os
import sys

def import_commands():
    this_path = os.path.dirname(__file__)
    path_UI   = this_path.replace('utilities_lib\\commands_utilities\\minus_commands', '')
    if not path_UI in sys.path:
        sys.path.append(path_UI)
import_commands()

import utilities_lib.window_utilities.UI_premade.confirm_dialog as confirm_dialog
reload(confirm_dialog)
import utilities_lib.commands_utilities.reset_attribut_addApply as reset_attribut_addApply
reload(reset_attribut_addApply)

import maya.cmds

class minus_bindPose_preroll:
    def __init__(self):
        self.first_frame     = 1001
        self.preroll_frame   = self.first_frame -3

        self.name_ns_chars   = 'CHARS'
        self.name_ns_forAnim = 'ForAnim'

        self.allow_keyFF     = False
        self.necessary_BP_chars = []
        self.necessary_WP_chars = []
        self.ctrl_noTouch    = {}


        self.reset = reset_attribut_addApply.reset_attribut_addApply()


        self.inc_arrow, self.inc_hyphen = '>>', '--'

    def characters(self):
        return ['pouf_coussin_coton',
                'colibri',
                'chenille_urticante_petite',
                'chenille_urticante_grosse',
                'chenille_urticante_a',
                'chenille_urticante_b',
                'chenille_urticante_c',
                'chenille_urticante_d',
                'araignee_poilue',
                'araignee_noire',
                'araignee_noire_mouillee',
                'araignee_noire_electrique']

    def find_characters(self):
        all_namespace = []

        try:
            all_chars = maya.cmds.namespaceInfo(self.name_ns_chars, ls=True)

            for char in all_chars:
                parts = char.split(':')  #-------------------- CHARS, > namechar <
                if parts[1] in self.characters():  #---------- si le nom du perso est dans la liste, on applique la bindPose
                    ids = maya.cmds.namespaceInfo(char, ls=True)
                    for id in ids:
                        full_ns = '%s:%s' % (id, self.name_ns_forAnim)
                        all_namespace.append(full_ns)
        except:
            pass

        return all_namespace

    def find_controllers(self, ns):
        name_ns = '%s:' % ns
        if maya.cmds.objExists('%swalk_ctrl' % (name_ns,)):
            set_controls = 'controls_set'
            self.ctrl_noTouch[ns]  = ['%swalk_ctrl' % (name_ns,), '%sfly_ctrl' % (name_ns,)]
        elif maya.cmds.objExists('%sc_traj_anim' % (name_ns,)):
            set_controls = '%sanim_set' % (name_ns,)
            self.ctrl_noTouch[ns]  = ['%sc_position_anim' % (name_ns,), '%sc_traj_anim' % (name_ns,), '%sc_fly_anim' % (name_ns,)]
        else:
            return False

        all_anim = maya.cmds.listConnections(set_controls)
        for ctrl in self.ctrl_noTouch[ns]:
            all_anim.remove(ctrl)
        if all_anim:
            return all_anim
        else:
            return False

    def find_attributes(self, ctrl):
        all_attr = maya.cmds.listAttr(ctrl, k=True, u=True, se=True)
        valid_attrs = []

        ignored_types = ['double3', 'string']
        for attr in all_attr:
            typeAt = maya.cmds.getAttr((ctrl + '.' + attr), type=True)  # get attribute's type

            if typeAt in ignored_types:
                pass
            else:
                lock = maya.cmds.getAttr('%s.%s' % (ctrl, attr), l=True)
                if not lock:
                    valid_attrs.append(attr)
        return valid_attrs

    def check_keyAtFirstFrame(self, char, controls):
        for ctrl in controls:
            all_attr = self.find_attributes(ctrl)
            for attr in all_attr:
                if not maya.cmds.selectKey('%s.%s' % (ctrl, attr), add=True, k=True, t=(self.first_frame, self.first_frame)):
                    return False
        return True

    def add_keyAtFirstFrame(self, controls):
        if self.allow_keyFF:
            print '%s Setting key at first frame...' % self.inc_hyphen
            if controls:
                for ctrl in controls:
                    all_attr = maya.cmds.listAttr(ctrl, k=True, u=True)
                    for at in all_attr:
                        try:
                            maya.cmds.setKeyframe('%s.%s' % (ctrl, at), t=self.first_frame)
                        except:
                            pass
        else:
            print 'Not setting key at first frame. Pass...'

    def check_worldPosition(self, char):
        controls = self.ctrl_noTouch[char]
        for ctrl in controls:
            all_attr = self.find_attributes(ctrl)
            for attr in all_attr:
                pose_FF  = maya.cmds.getAttr('%s.%s' % (ctrl, attr), t=self.first_frame)
                pose_BPF = maya.cmds.getAttr('%s.%s' % (ctrl, attr), t=self.preroll_frame)
                if not pose_FF == pose_BPF:
                    return False
        return True


    def check_bindPoseNecessary(self, char, controls):
        for ctrl in controls:
            all_attr = self.find_attributes(ctrl)

            reset_values = {}
            if maya.cmds.objExists(ctrl + '.resetAttr'):
                values = maya.cmds.getAttr((ctrl + '.resetAttr'), asString=True)
                reset_values = eval(values)
            if not reset_values:
                return True
            for attr in all_attr:
                if attr in reset_values.keys():
                    pose_BPF = maya.cmds.getAttr('%s.%s' % (ctrl, attr), t=self.preroll_frame)
                    if not round(pose_BPF,4) == round(reset_values[attr], 4):
                        return True
        return False

    def apply_bindPose(self, listCtrl=None):
        if not listCtrl:
            return

        this_frame = maya.cmds.currentTime(q=True)
        maya.cmds.currentTime(self.preroll_frame)


        ## IF CTRL IS CONSTRAINTED
        anim_to_reset = []
        for anim in listCtrl:
            all_attrs = self.find_attributes(anim)
            for attr in all_attrs:
                if attr.startswith('blendParent'):
                    maya.cmds.setKeyframe(anim, t=self.preroll_frame, at=attr, v=0)

            self.reset.apply_resetAttribut(listObj=[anim], setKey=True)
        ## RESET ATTRIBUTES
        anim_to_reset = listCtrl
        self.reset.apply_resetAttribut(listObj=anim_to_reset, setKey=True)

        maya.cmds.currentTime(this_frame)

        print 'Done. Added animation key on controllers at preroll frame.'

    def apply_worldPosition(self, char):
        controls = self.ctrl_noTouch[char]
        for ctrl in controls:
            all_attr = self.find_attributes(ctrl)
            for attr in all_attr:
                pose_FF = maya.cmds.getAttr('%s.%s' % (ctrl, attr), t=self.first_frame)
                maya.cmds.setKeyframe(ctrl, t=self.preroll_frame, at=attr, v=pose_FF)

    def set_allowKeyFirstFrame(self, value):
        self.allow_keyFF = value

    def run(self):
        print '\n//////////////////////////////////////////'
        print   '///       BIND POSE FOR PREROLL        ///'
        print   '///       on characters with fur       ///'
        print   '//////////////////////////////////////////'
        ###################################################################################
        print '\n First   frame = %s' % self.first_frame
        print   ' Preroll frame = %s' % self.preroll_frame
        ###################################################################################
        print '\n#####    Searching for characters    #####'
        all_chars = self.find_characters()
        if all_chars:
            print 'Characters found:'
            for char in all_chars:
                parts = char.split(':')
                print '------------------ %s' % ':'.join(parts[1:3])
        else:
            maya.cmds.warning( 'Found no eligible characters. \nENDING WORK' )
            return
        ###################################################################################
        print '\n#####       Applying bindPose        #####'
        for char in all_chars:
            parts = char.split(':')
            print '%s CHAR   %s' % (self.inc_arrow*2, ':'.join(parts[1:3]))
            print '%s Searching for controllers...' % self.inc_hyphen
            controls = self.find_controllers(char)
            if controls:
                print 'Controllers found. Continue...'
            else:
                print 'Controllers NOT found. Pass...'

            if controls:
                print '\n%s Applying bindPose...' % self.inc_hyphen
                if self.necessary_BP_chars:  # ----------------- si cette liste existe, n'applique la bindpose que sur les persos dont c'est necessaire.
                    if char in self.necessary_BP_chars:
                        self.apply_bindPose(listCtrl=controls)
                else:  # --------------------------------------- sinon applique la BP sur tous les persos
                    if self.check_bindPoseNecessary(char, controls):
                        self.apply_bindPose(listCtrl=controls)
                    else:
                        print 'Already in bindpose. Pass...'

            print '\n\n'
        ###################################################################################
        print '%s BIND POSE FOR PREROLL  -  DONE' % (self.inc_arrow*2)
        print   '//////////////////////////////////////////'
        ###################################################################################


    def get_message(self):
        message = 'BINDPOSE  -  PREROLL\n'
        all_chars = self.find_characters()
        if all_chars:
            message += '\nPersonnages trouves:'
            for c in all_chars:
                message += '\n        %s' % (c,)
        else:
            message = '\nPas de personnages a bindPoser pour le preroll.'
            return message

        not_necessary_BP = ''
        self.necessary_BP_chars = []
        for char in all_chars:
            controllers = self.find_controllers(char)
            if not self.check_bindPoseNecessary(char, controllers):
                not_necessary_BP += '\n        %s' % (char,)
            else:
                self.necessary_BP_chars.append(char)

        message = self.print_listSpec(message, '\n\nPersonnages deja en bindPose :', not_necessary_BP)
        message += '\n\nVERIFIER  cle d\'anim en premiere frame'
        message += '\nVERIFIER  la pose de MOTION BLUR'

        print '\n\n', message
        return message

    def print_listSpec(self, message, label, spec):
        if spec:
            message += label
            message += spec
        return message
