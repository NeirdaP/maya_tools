from ..view import View
from supa.lib.py_tools.features.neo_pymonk.view import dialogs
from smks_core.logging import LOGGER


class ViewController(object):
    """
    Holds every attribute, method and property relative to the view
    """

    def __init__(self):
        super(ViewController, self).__init__()
        self.view = View(self)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def selected_char_name(self):
        return self.view.selected_char_name

    def show_view(self):
        self.view.show()

    def get_char_name(self, asset=''):
        """
        Run an InputDialog to ask the User to type a name

        :param asset: asset_name
        :type asset: string or unicode, optionnal
        :return: char name
        :rtype: str
        """
        name_dialog = dialogs.NameInputDialog(name=asset, parent=self.view)
        if name_dialog.exec_():
            char_name = name_dialog.textValue()
            return char_name
        else:
            raise NameError('Unable to get character name.')

    def update_chars_combo_box(self):
        """
        Ask the view to trigger chars_combo_box update
        """
        LOGGER.debug('self.model.chars: {}'.format(self.model.chars))
        self.view.update_chars_combo_box(self.model.chars)

    def update_char_edit_widget_display(self):
        self.view.update_char_edit_widget_display(self.model.chars)
