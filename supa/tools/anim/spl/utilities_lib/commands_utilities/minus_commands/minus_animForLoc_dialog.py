import os, sys
import minus_animForLocators
reload(minus_animForLocators)
setup = minus_animForLocators.AnimForLoc()

def import_commands():
    this_path = os.path.dirname(__file__)
    path_UI   = this_path.replace('commands_utilities\\minus_commands', 'window_utilities\\UI_premade')
    if not path_UI in sys.path:
        sys.path.append(path_UI)
import_commands()
import buttonOnly_dialog
reload(buttonOnly_dialog)

class animForLoc_dialog:
    def create_dialog(self):
        toolName = 'animForLoc_dialog'

        dial = buttonOnly_dialog.buttonOnly_dialog('Create control for locators', toolName)
        dial.add_title('Galion salle des moteurs')
        # dial.add_button('Galion salle des moteurs', setup.create_animLocFor_galionSalleDesMoteurs)
        dial.add_button('All pile_a', setup.create_animLocFor_pileA)
        dial.add_button('All fusibles', setup.create_animLocFor_allFusibles)
        dial.add_button('All allumettes', setup.create_animLocFor_allumettes)
        dial.show(dockable=False)