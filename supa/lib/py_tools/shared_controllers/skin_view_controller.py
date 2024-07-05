from typing import Callable

from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER

from smks_core.exceptions import MissingInfluencesError

from smks_core.maya.controllers.rigging_controller import MayaRiggingController
from smks_core.maya.deformers.skin_clusters.get.pymel import get_skin_clusters
from smks_core.python.properties import model_property

from supa.lib.py_tools.features.remap_dialog.controller import (
    RemapDialogController)
from supa.lib.py_tools.qt.widgets.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class SkinViewController(MayaRiggingController):

    @staticmethod
    def _remap_missing_influences(
            missing_influences_error: MissingInfluencesError) -> dict:
        """
        Cast a RemapDialogController to help user define a remap table
        for missing skinning influences to match missing joints with existing
        joints from the scene through a QDialog.
        Args:
            missing_influences_error: exception instance with a
            missing_influences attribute and a message.

        Returns:
            Remap dict

        Raises:
            MissingInfluencesError: if no remap_dict can be acquired from user.

        """
        missing_influences = missing_influences_error.missing_influences
        remap_controller = RemapDialogController(missing_influences)
        return remap_controller.get_remap_dict_from_user()

    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    selected_source_skin_cluster = model_property(
            'selected_source_skin_cluster', None)
    selected_destination_skin_cluster = model_property(
            'selected_destination_skin_cluster', None)

    def import_skin_weights_on_item(self, skin_data_directory: str, item,
                                    ext: str, remap_dict=None):
        _remap_dict = None
        try:
            self._import_skin_weights_on_item(skin_data_directory, item, ext)
        except MissingInfluencesError as e:
            _remap_dict = self._remap_missing_influences(e)
            LOGGER.info(f'_remap_dict: {_remap_dict}')
            if not _remap_dict:
                LOGGER.error(f'Expected a remap_dict for missing influences, '
                             f'got: {_remap_dict}')
                return e

            LOGGER.info(f'_remap_dict: {_remap_dict}')
            self._import_skin_weights_on_item(skin_data_directory, item,
                                              ext, remap_dict=_remap_dict)

    def set_selected_source_skin_cluster(self, skin_cluster):
        self.selected_source_skin_cluster = skin_cluster
        self.view.source_skin_cluster_widget.update_selected_skin_cluster(
                skin_cluster)

    def set_selected_destination_skin_cluster(self, skin_cluster):
        self.selected_destination_skin_cluster = skin_cluster

    @staticmethod
    def set_geometry_from_deformable(deformable: Transform,
                                     widget: SkinClusterInputWidget,
                                     callback: Callable) -> str:
        """
        Specific controller method for SkinClusterInputWidget that allows to
        fill in the QLineEdit and QComboBox from current selection.
        Args:
            deformable:
            widget: SkinClusterInputWidget instance
            callback: optional callback to connect to the combo_box
        """
        widget.update_selected_geometry(deformable.name())
        skin_clusters = get_skin_clusters(deformable)
        amount = len(skin_clusters)
        if amount < 2:
            widget.set_combo_box_state(False)
            if amount == 1:
                unique_skin_cluster = skin_clusters[0].name()
                widget.update_selected_skin_cluster(unique_skin_cluster)
                return unique_skin_cluster
        else:
            widget.set_combo_box_state(True)
            skin_cluster_names = [_.name() for _ in skin_clusters]
            widget.update_skin_clusters(skin_cluster_names)
            widget.skin_clusters_combo_box.currentTextChanged.connect(callback)

    def set_source_geometry(self, deformable: Transform,
                                           widget: SkinClusterInputWidget):
        """
        Use the factorized method set_geometry_from_selection to update the
        view widgets responsible for source_geometry and
        source_skin_clusters, as well as selected_source_skin_cluster,
        if only one source_skin_cluster is found from geometry.
        Args:
            deformable: geometry that can be deformed by a skinCluster.
            widget: QWidget subclass instance of type SkinClusterInputWidget.
        """
        unique_skin_cluster = self.set_geometry_from_deformable(
                deformable, widget, self.set_selected_source_skin_cluster)
        if unique_skin_cluster:
            self.set_selected_source_skin_cluster(unique_skin_cluster)

    def set_destination_geometry(
            self, deformable: Transform, widget: SkinClusterInputWidget):
        """
        Use the factorized method set_geometry_from_selection to update the
        view widgets responsible for destination_geometry and
        destination_skin_clusters, as well as
        selected_destination_skin_cluster, if only one destination_skin_cluster
        is found from geometry.
        Args:
            deformable: geometry that can be deformed by a skinCluster.
            widget: QWidget subclass instance of type SkinClusterInputWidget.
        """
        unique_skin_cluster = self.set_geometry_from_deformable(
                deformable, widget, self.set_selected_destination_skin_cluster)
        if unique_skin_cluster:
            self.set_selected_destination_skin_cluster(unique_skin_cluster)

    def set_source_geometry_from_selection(self):
        widget = self.get
        self.set_source_geometry(self.deformable_item,
                                 self.source_skin_cluser_input_widget)

    def set_destination_geometry_from_selection(self):
        self.set_destination_geometry(self.deformable_item,
                                      self.source_skin_cluser_input_widget)