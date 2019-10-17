
"""Shapes Export."""
import logging
import os
import maya.cmds
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.qt import dialogs, smart_widgets as sw
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.rigging import curve_tools
# reload(selection)
# reload(dialogs)
# reload(sw)
# reload(tools)
# reload(curve_tools)


class ShapesExport(QtWidgets.QWidget):
    """Shapes Export."""

    ui_name = 'ShapesExport'

    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super(ShapesExport, self).__init__(*args, **kwargs)
        self.model = model

        layout = QtWidgets.QVBoxLayout()
        h_layout = QtWidgets.QHBoxLayout()

        settings = (
            (self.export_shape_data, 'shape_export'),
            (self.import_shape_data, 'shape_import')
        )
        for callback, icon in settings:
            button = sw.SmartButton(
                callback=callback, icon=sw.SmartIcon(icon))
            h_layout.addWidget(button)
        layout.addLayout(h_layout)
        layout.addStretch()
        self.setLayout(layout)

    def check_export_items(self):
        """Check Export Items."""
        return True

    def export_shape_data(self):
        """Export Shape data from selected items."""
        selected_curves = selection.get_selected_curves()
        items_amount = len(selected_curves)

        self.confirm_dialog = dialogs.ConfirmDialog(
            "{} items selected.\n\nDo you want to export these shapes data?"
            .format(items_amount))
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            logging.info('Export cancelled.')
            return False

        if self.check_export_items():
            destination_file_path = tools.get_default_file_path(
                scene_type='shapes')
            logging.info(
                'destination_file_path: {}'.format(destination_file_path))

            # check if directory exists
            dir_name = os.path.dirname(destination_file_path)
            logging.info('dir_name: {}'.format(dir_name))
            if not os.path.isdir(dir_name):
                logging.warning('Directory does not exist! Creating it...')
                os.mkdir(dir_name)

            # Save animation as a json file
            save = 1
            if os.path.isfile(destination_file_path):
                self.confirm_dialog = dialogs.ConfirmDialog(
                    "destination_file_path already exists:"
                    "\n{}"
                    "\n\nDo you want to override it?"
                    .format(destination_file_path))

                override = self.confirm_dialog.exec_()
                if not override:
                    save = 0
                    scene.mPrint("Export cancelled by User.")

            if save:
                progress_dialog = dialogs.ProgressDialog(
                    'Saving animation data...')

                def progress_callback(
                        progress=None,
                        maximum=None,
                        label_text=None,
                        query=None):

                    if query:
                        logging.debug("querying '{}'...".format(query))
                        if query == 'progress':
                            queried_value = progress_dialog.value()
                        elif query == 'maximum':
                            queried_value = progress_dialog.maximum()
                        else:
                            raise RuntimeError(
                                'Non-valid query {}.'.format(query))

                        logging.debug(
                            "Found: '{}'...".format(queried_value))

                        return queried_value
                    else:
                        if maximum:
                            logging.debug('setting maximum...')
                            progress_dialog.setMaximum(maximum)
                        if progress:
                            logging.debug(
                                'setting progress value...{}'.format(progress))
                            progress_dialog.setValue(progress)
                        if label_text:
                            logging.debug(
                                'setting label_text value...{}'
                                .format(label_text))
                            progress_dialog.setLabelText(label_text)

                if curve_tools.export_curve_scripts(
                    items=selected_curves,
                    destination_file_path=destination_file_path,
                    progress_callback=progress_callback
                ):
                    logging.debug(
                        'Successfully written animation file: \n{}...'
                        .format(destination_file_path))

    def import_shape_data(self):
        """Import shape Data."""
        # Get Selected Curves
        selected_curves = selection.get_selected_curves()
        if not selected_curves:
            logging.error('Please select at least one nurbs item first')
            return False

        # Ask User for Action Confirmation
        items_amount = len(selected_curves)
        plural = False
        if items_amount > 1:
            plural = True

        self.confirm_dialog = dialogs.ConfirmDialog(
            "Do you want to import shape data on {} selected item{}?"
            .format(items_amount, 's' * plural))
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            logging.info('Export cancelled.')
            return False

        logging.info(
            'Importing shape data on {} item{}...'.format(
                items_amount, 's' * plural))

        source_file_path = tools.get_default_file_path(scene_type='shapes')
        logging.info('source_file_path: {}'.format(source_file_path))

        progress_dialog = dialogs.ProgressDialog(
            'Saving animation data...')

        def progress_callback(
                progress=None,
                maximum=None,
                label_text=None,
                query=None):

            if query:
                logging.debug("querying '{}'...".format(query))
                if query == 'progress':
                    queried_value = progress_dialog.value()
                elif query == 'maximum':
                    queried_value = progress_dialog.maximum()
                else:
                    raise RuntimeError(
                        'Non-valid query {}.'.format(query))

                logging.debug(
                    "Found: '{}'...".format(queried_value))

                return queried_value
            else:
                if maximum:
                    logging.debug('setting maximum...')
                    progress_dialog.setMaximum(maximum)
                if progress:
                    logging.debug(
                        'setting progress value...{}'.format(progress))
                    progress_dialog.setValue(progress)
                if label_text:
                    logging.debug(
                        'setting label_text value...{}'
                        .format(label_text))
                    progress_dialog.setLabelText(label_text)

        curve_tools.import_curve_scripts(
            items=selected_curves,
            source_file_path=source_file_path,
            progress_callback=progress_callback)