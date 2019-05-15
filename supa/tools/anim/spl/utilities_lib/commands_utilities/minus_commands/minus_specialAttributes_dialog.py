import os
import sys

def import_commands():
    this_path = os.path.dirname(__file__)
    path_UI   = this_path.replace('\\commands_utilities\\minus_commands', '')
    if not path_UI in sys.path:
        sys.path.append(path_UI)
import_commands()

import window_utilities.UI_premade.buttonOnly_dialog   as buttonOnly_dialog
import minus_wingsAutoAnim
import minus_wingsOpenAttribute
import minus_setupEyeShader_dialog

reload(buttonOnly_dialog)
reload(minus_wingsAutoAnim)
reload(minus_wingsOpenAttribute)
reload(minus_setupEyeShader_dialog)



class minus_specialAttributes_dialog():
    def __init__(self):
        self.is_explaining = False
        self.balise = '[MINUS - SPEC]  '
    def build(self):
        toolName = 'minus_setupSpec_dialog'
        self.dial = buttonOnly_dialog.buttonOnly_dialog('MINUS  SETUP  - Specificities', toolName)

        self.dial.add_title('MAITRE  SHIFU  IS  IN...')
        # INFORMATIONS
        self.btn_info = self.dial.add_button('DO COMMANDS MODE', self.set_info_mode)
        self.dial.add_separator()
        # FLY SYSTEM
        self.dial.add_separator()
        self.dial.add_button('ADD FLY SYSTEM', self.add_fly_system)
        # FLY ATTRIBUTES
        self.dial.add_separator()
        self.dial.add_button('ADD FLY ATTRIBUTES', self.add_fly_attributes)
        # EYE SHADER
        self.dial.add_separator()
        self.dial.add_button('SETUP EYE SHADER', self.setup_eye_shader)


        self.dial.show()

    def set_info_mode(self):
        if self.is_explaining:
            self.btn_info.setText('DO COMMANDS MODE')
            self.is_explaining = False
            print '\n{0}En mode "COMMAND", cliquer sur un bouton excutera la commande coresspondante'.format(self.balise)
        else:
            self.btn_info.setText('INFORMATIONS MODE')
            self.is_explaining = True
            print '\n{0}En mode "INFORMATIONS", cliquer sur un bouton fera un print explicatif de la commande correspondante'.format(self.balise)

    def add_fly_system(self):
        if self.is_explaining:
            message = ['\n']
            message.append('[Minus - Fly system]')
            message.append('Ajoute l\'option "fly" sur le personnage')
            message.append('Le setup doit avoir les controleurs : "l/r_wing_1_anim"')
            message.append('ET ces controleurs doivent avoir un attribut float nomme "open", qui va de 0->1')
            message.append('Ces controleurs doivent avoir les valeurs des transformes a zero')
            print '\n'.join(message)
        else:
            minus_wingsAutoAnim.minus_wingsAutoAnim().run()

    def add_fly_attributes(self):
        if self.is_explaining:
            message = ['\n']
            message.append('[Minus - Fly Attributes]')
            message.append('Ajoute les attributs "fly" sur le locator de GEOMETRIE de l\'asset')
            message.append('Le setup doit DEJA avoir le systeme de fly')
            message.append('S\'il y a des controleurs : "l/r_elytra_1_anim", ceux-ci doivent avoir un attribut float nomme "open"')
            print '\n'.join(message)
        else:
            setup = minus_wingsOpenAttribute.minus_wingsOpenAttribute()
            setup.set_asset(setup.get_asset())
            setup.run()


    def setup_eye_shader(self):
        if self.is_explaining:
            message = ['\n']
            message.append('[Minus - Setup eye shader]')
            message.append('Ouvre une UI qui permet de setuper le shader des yeux')
            message.append('Doit etre presents dans la scene : les geo des yeux nommees "L/R_eye_geo", un setup')
            message.append('Le plugin "cgfx_shader" doit etre loade')
            message.append('Le bouton "Create ALL Eyes" va chercher les geometries citees ci-dessus, ainsi que les controleurs d\'yeux correspondant')
            message.append('Si cela ne fonctionne pas, il est possible de definir les differents objets un par un')
            message.append('Mettre a 1 l\'attribut "c_eye_anim.eyesOffsetDisplay" pour afficher les controleurs du shader')
            message.append('')
            message.append('ENFIN, skinner les geometrie des yeux')
            print '\n'.join(message)
        else:
            dial = minus_setupEyeShader_dialog.minus_setupEyeShader_dialog()
            dial.build()
            dial.show()
