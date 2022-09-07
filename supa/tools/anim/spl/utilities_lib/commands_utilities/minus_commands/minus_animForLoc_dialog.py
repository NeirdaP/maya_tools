from . import minus_animForLocators
setup = minus_animForLocators.AnimForLoc()

from supa.tools.anim.spl.utilities_lib.window_utilities.UI_premade import buttonOnly_dialog

class animForLoc_dialog:
    def create_dialog(self):
        toolName = 'animForLoc_dialog'

        dial = buttonOnly_dialog.buttonOnly_dialog('Create control for locators', toolName)
        dial.add_title('Galion salle des moteurs')
        dial.add_button('All pile_a', setup.create_animLocFor_pileA)
        dial.add_button('All fusibles', setup.create_animLocFor_allFusibles)
        dial.add_button('All allumettes', setup.create_animLocFor_allumettes)
        dial.show(dockable=False)
