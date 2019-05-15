import os, sys

def import_commands():
    this_path = os.path.dirname(__file__)
    path_UI   = this_path.replace('utilities_lib\\commands_utilities\\minus_commands', '')
    if not path_UI in sys.path:
        sys.path.append(path_UI)
import_commands()

import utilities_lib.window_utilities.UI_premade.buttonOnly_dialog as buttonOnly_dialog
reload(buttonOnly_dialog)
import utilities_lib.window_utilities.UI_premade.confirm_dialog as confirm_dialog
reload(confirm_dialog)


import minus_bindPose_preroll
reload(minus_bindPose_preroll)
import minus_coxProxyVis
reload(minus_coxProxyVis)
import minus_fixCameraAnim
reload(minus_fixCameraAnim)


class minus_animSceneForRender_dialog:
    def build(self):
        toolName = 'animSceneForRender_dialog'
        self.dial = buttonOnly_dialog.buttonOnly_dialog('Clean anim scene for render', toolName)

        self.dial.add_title('Got to go...')
        # FIX CAMERA ANIM
        self.dial.add_separator()
        self.dial.add_button('FIX CAMERA ANIM', self.fix_cameraAnim)
        # BINDPOSE PREROLL
        self.dial.add_separator()
        self.dial.add_button('BIND POSE pour le Preroll', self.bindpose_forPreroll)
        # COX GEOMETRY
        self.dial.add_separator()
        self.dial.add_title('COX  -  Geometry DEF')
        self.dial.add_multiButtons(layout='H', dict_btn={'HIGH': lambda:self.cox_proxySwitch(0), 'LOW': lambda:self.cox_proxySwitch(1)})

        # ALL
        self.dial.add_space()
        self.dial.add_separator()
        btn_fast = self.dial.add_button('FAST', self.run_all)
        self.dial.set_widColor(btn_fast, [120, 150, 80], 'black')

        self.dial.show(dockable=False)

    def run_all(self):
        message =  'Executer tous les scripts ?\n'
        message += '\n        - Nettoyer l\'anim de la Camera'
        message += '\n                VERIFER la timeline'
        message += '\n        - Bind pose pour le preroll'
        message += '\n                VERIFER pose en premiere frame\n                et pose MOTION BLUR'
        message += '\n        - Afficher toutes les cox en HIGH def'

        conf_dial = confirm_dialog.confirm_dialog(self.dial, message, isCentered=False)
        res = conf_dial.exec_()
        if res == conf_dial.Accepted:
            self.fast()

        conf_dial.deleteLater()

    def fast(self):
        '''
        run all the scripts
        :return:
        '''
        # FIX CAMERA ANIM
        fix = minus_fixCameraAnim.minus_fixCameraAnim()
        fix.run()
        # BIND POSE FOR PREROLL
        act = minus_bindPose_preroll.minus_bindPose_preroll()
        act.run()
        # COX in HIGH DEF
        cox_proxy = minus_coxProxyVis.minus_coxProxyVis()
        cox_proxy.set_high()

    def fix_cameraAnim(self):
        fix = minus_fixCameraAnim.minus_fixCameraAnim()
        conf_dial = confirm_dialog.confirm_dialog(self.dial, fix.get_message(), isCentered=False)
        res = conf_dial.exec_()
        if res == conf_dial.Accepted:
            fix.run()

        conf_dial.deleteLater()

    def bindpose_forPreroll(self):
        act       = minus_bindPose_preroll.minus_bindPose_preroll()
        conf_dial = confirm_dialog.confirm_dialog(self.dial, act.get_message(), isCentered=False)
        res       = conf_dial.exec_()
        if res == conf_dial.Accepted:
            act.run()

        conf_dial.deleteLater()

    def cox_proxySwitch(self, state):
        cox_proxy = minus_coxProxyVis.minus_coxProxyVis()
        cox_proxy.set_vis(state)
        cox_proxy.run()