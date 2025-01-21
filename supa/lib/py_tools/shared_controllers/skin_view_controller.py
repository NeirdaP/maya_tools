from typing import Callable, List, Optional

import pymel.core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, SkinCluster

from smks_core.logging import LOGGER, get_

from smks_core.exceptions import (MissingInfluencesError, NoSkinClusterError,
                                  SelectionError, TooManyDeformablesError)
from smks_core.maya.controllers.rigging_controller import MayaRiggingController
from smks_core.maya.decorators import undoable

from smks_core.maya.deformers.skin_clusters.config import MirrorTuple
from smks_core.maya.deformers.skin_clusters.create import create_skin_cluster
from smks_core.maya.deformers.skin_clusters.enums import (SkinClusterArg,
                                                          SurfaceAssociation,
                                                          InfluenceAssociation)
from smks_core.maya.deformers.skin_clusters.get.pymel import (
    get_skin_clusters, get_skin_cluster_config_dict, check_skin_clusters_order)
from smks_core.maya.deformers.skin_clusters.set.pymel import (
    update_dest_skin_cluster)
from smks_core.maya.deformers.skin_clusters.tools import (
    copy_skin, create_destination_skin_cluster_from_source,
    get_geometries_from_items, make_skin_cluster_unique, restore_skin_clusters,
    get_shape_orig)
from smks_core.maya.nodes.shapes.get.cmds import get_deformables_from_items
from smks_core.maya.nodes.tools import check_maya_geometry
from smks_core.maya.selection.pymel import get_related_transforms
from smks_core.python.lists import get_list_as_string
from smks_core.python.object_types import check_type
from smks_core.python.properties import model_property

from supa.lib.py_tools.features.remap_dialog.controller import (
    RemapDialogController)
from supa.lib.py_tools.features.skinning_panel.dialogs.\
    skin_cluster_selection_dialog import SkinClusterSelectionDialog
from supa.lib.py_tools.qt.decorators import show_error_dialog

from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.qt.widgets.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class SkinClusterTuple(object):
    def __init__(self, geometry, skin_clusters, skin_cluster):
        super().__init__()
        self.geometry = geometry
        self.skin_clusters = skin_clusters
        self.skin_cluster = skin_cluster
        self.has_many_skin_clusters = len(skin_clusters) > 1
        self.index = None
        self.shape_orig = None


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

    @staticmethod
    def _set_skin_cluster_combo_box(widget, skin_clusters, callback):
        """
        Set the state of the skin_clusters_combo_box depending on the amount
        of skin_clusters provided and connect the textActivated callback.
        Args:
            widget:
            skin_clusters:
            callback:

        Returns:

        """
        amount = len(skin_clusters)
        if amount < 2:
            widget.set_combo_box_state(False)
            if amount == 1:
                unique_skin_cluster = skin_clusters[0].name()
                widget.update_selected_skin_cluster(unique_skin_cluster)
        else:
            widget.set_combo_box_state(True)
            skin_cluster_names = [_.name() for _ in skin_clusters]
            widget.update_skin_clusters(skin_cluster_names)
            widget.skin_clusters_combo_box.textActivated.connect(callback)

        LOGGER.info(f'Returning skin_clusters: {skin_clusters}')
        return skin_clusters

    @classmethod
    def _set_geometry_from_deformable(
            cls, deformable: Transform, widget: SkinClusterInputWidget,
            callback: Callable, selected_components=None) -> List[SkinCluster]:
        """
        Specific controller method for SkinClusterInputWidget that allows to
        fill in the QLineEdit and QComboBox from current selection.
        Args:
            deformable:
            widget: SkinClusterInputWidget instance
            callback: optional callback to connect to the combo_box
        """
        widget.update_selected_geometry(deformable.name())
        if selected_components:
            str_components = [str(_) for _ in selected_components]
            components_string = get_list_as_string(str_components)
            widget.update_selected_components(components_string)
        skin_clusters = get_skin_clusters(deformable)
        LOGGER.info(f'skin_clusters: {skin_clusters}')
        return cls._set_skin_cluster_combo_box(widget, skin_clusters, callback)

    @classmethod
    def _set_geometry_from_transforms_or_components(
            cls, items: List[PyNode],
            widget: SkinClusterInputWidget,
            callback: Callable) -> List[SkinCluster]:
        """
        Specific controller method for SkinClusterInputWidget that allows to
        fill in the QLineEdit and QComboBox from current selection.
        Args:
            items: list of transform nodes or shape components.
            widget: SkinClusterInputWidget instance
            callback: optional callback to connect to the combo_box
        """
        label = get_list_as_string(items)
        LOGGER.info(f'label: {label}')
        widget.update_selected_geometry(label)
        skin_clusters = set()
        for item in items:
            skin_clusters.update(get_skin_clusters(item))

        LOGGER.info(f'skin_clusters: {skin_clusters}')
        return cls._set_skin_cluster_combo_box(widget, skin_clusters, callback)

    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view

        self.influence_association1 = InfluenceAssociation.LABEL
        self.influence_association2 = InfluenceAssociation.NAME
        self.influence_association3 = InfluenceAssociation.ONE_TO_ONE
        self.surface_association = SurfaceAssociation.CLOSEST_COMPONENT

        self.yes_for_all = True

    influence_association1 = model_property('influence_association1', None)
    influence_association2 = model_property('influence_association2', None)
    influence_association3 = model_property('influence_association3', None)
    surface_association = model_property('surface_association', None)
    yes_for_all = model_property('yes_for_all', None)
    source_item = model_property('source_item', None)
    dest_geometry = model_property('dest_geometry', None)
    destination_components = model_property('destination_items', None)
    source_skin_clusters = model_property('source_skin_clusters', None)
    dest_skin_clusters = model_property('dest_skin_clusters', None)
    selected_source_skin_cluster = model_property(
            'selected_source_skin_cluster', None)
    selected_destination_skin_cluster = model_property(
            'selected_destination_skin_cluster', None)

    @property
    def model(self) -> object:
        return self._model

    @property
    def view(self) -> MayaDialog:
        return self._view

    @property
    def influence_association(self):
        return tuple([_ for _ in (
        self.influence_association1, self.influence_association2,
        self.influence_association3) if _])

    @property
    def destination_geos(self):
        return get_geometries_from_items(self.destination_components)

    @property
    def destination_geo(self):
        destination_geos = self.destination_geos
        if len(destination_geos) > 1:
            raise SelectionError('Found more than one geometry from '
                                 f'self.destination_items: '
                                 f'{self.destination_components}.')
        elif not destination_geos:
            raise SelectionError('No geometry could be found from '
                                 f'self.destination_items: '
                                 f'{self.destination_components}.')
        geo, components = self.destination_geos.items()
        return geo

    def set_source_item(self, item):
        self.source_item = item

    def _set_selected_source_skin_cluster(self, skin_cluster: Optional[str]):
        self.selected_source_skin_cluster = skin_cluster
        self.view.source_skin_cluster_widget.update_selected_skin_cluster(
                skin_cluster)

    def _set_selected_destination_skin_cluster(self,
                                               skin_cluster: Optional[str]):
        LOGGER.info(f'Setting destination skin_cluster...')
        LOGGER.info(f'skin_cluster: {skin_cluster}')
        self.selected_destination_skin_cluster = skin_cluster
        self.view.dest_skin_cluster_widget.update_selected_skin_cluster(
                skin_cluster)
        LOGGER.info(f'self.selected_destination_skin_cluster: '
                    f'{self.selected_destination_skin_cluster}')

    def _set_source_geometry(self, deformable: Transform,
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
        self.source_skin_clusters = self._set_geometry_from_deformable(
                deformable, widget, self._set_selected_source_skin_cluster)
        if not self.source_skin_clusters:
            self._set_selected_source_skin_cluster(None)  # reset field
        if len(self.source_skin_clusters) == 1:
            self._set_selected_source_skin_cluster(
                    self.source_skin_clusters[0].nodeName())

    def _set_destination_geometry(self, transforms: List[Transform],
                                  widget: SkinClusterInputWidget,
                                  selected_items: List[PyNode]=None):
        """
        Use the factorized method set_geometry_from_selection to update the
        view widgets responsible for destination_geometry and
        destination_skin_clusters, as well as
        selected_destination_skin_cluster, if only one destination_skin_cluster
        is found from geometry.
        Args:
            transforms: list of transforms which shape can be deformers by a
            skinCluster.
            selected_items: list of geometries, or specific components.
            widget: QWidget subclass instance of type SkinClusterInputWidget.
        """
        skin_clusters = []
        check_type(transforms, list, 'transforms')

        str_items = [str(item) for item in transforms]
        deformables = get_deformables_from_items(str_items)
        if len(deformables) > 1:
            raise TooManyDeformablesError('Expected only one deformable shape,'
                                          f' got: {deformables}.')
        self.dest_geometry = pm.PyNode(deformables[0])
        skin_clusters = self._set_geometry_from_deformable(
                self.dest_geometry, widget,
                self._set_selected_destination_skin_cluster,
                selected_components=selected_items)
        self.dest_skin_clusters = skin_clusters
        if not self.dest_skin_clusters:
            self._set_selected_destination_skin_cluster(None) # reset field
        if len(self.dest_skin_clusters) == 1:
            self._set_selected_destination_skin_cluster(
                    self.dest_skin_clusters[0].nodeName())

    @staticmethod
    def _prepare_skin_cluster_for_copy_skin(data: SkinClusterTuple) -> int:
        has_many_skin_clusters = len(data.skin_clusters) > 1
        LOGGER.info(f'has_many_skin_clusters: {has_many_skin_clusters}')

        index = None
        if has_many_skin_clusters:
            LOGGER.info(f'Making skinCluster {data.skin_cluster} unique...')
            check_type(data.geometry, Transform)
            check_type(data.skin_cluster, SkinCluster)
            skin_clusters, index = make_skin_cluster_unique(data.geometry,
                                                            data.skin_cluster)
        return index

    @staticmethod
    def _restore_skin_cluster_after_copy_skin(data):
            LOGGER.info(f'Restoring skinCluster {data.skin_cluster}...')
            restore_skin_clusters(data.shape_orig, data.skin_cluster,
                                  data.skin_clusters, data.index,
                                  data.geometry)

    @staticmethod
    def _get_skin_cluster_from_user(geometry: Transform,
                                    skin_clusters: list) -> SkinCluster:
        """
        Ask the user to select a single skin cluster among a list of
        skinCluster nodes.
        Args:
            skin_clusters: list of skinCluster nodes.

        Returns:
            single skinCluster node.

        """
        selection_dialog = SkinClusterSelectionDialog(geometry, skin_clusters)
        result = selection_dialog.exec_()
        if result:
            selected_skin_cluster = selection_dialog.selected_skin_cluster
            return selected_skin_cluster

    # @staticmethod
    # def _get_skin_cluster_from_geometry(geometry):
    #     LOGGER.info(f'Getting skin_cluster nodes from geometry: {geometry}...')
    #     skin_clusters = get_skin_clusters(geometry)
    #     LOGGER.info(f'{get_(1)}skin_clusters: {skin_clusters}')
    #     if not skin_clusters:
    #         raise NoSkinClusterError(f'Expected skinCluster from {geometry}, '
    #                                  f'got: {skin_clusters}.')
    #     if len(skin_clusters) == 1:
    #         return skin_clusters[0]
    #     else:
    #         raise MultipleSkinClustersError('Expected exactly one '
    #                                         'skinCluster node deforming '
    #                                         f'geometry: {geometry}, '
    #                                         f'got: {skin_clusters}')
    #         # return self._get_skin_cluster_from_user(geometry, skin_clusters)

    # def _get_dest_skin_cluster_from_geometry(self, geometry,
    #                                          source_skin_cluster, mirror):
    #     try:
    #         return self._get_skin_cluster_from_geometry(geometry)
    #     except NoSkinClusterError as e:
    #         LOGGER.warning(str(e))
    #         config_dict = get_skin_cluster_config_dict(source_skin_cluster,
    #                                                    mirror)
    #         return get_dest_skin_cluster(geometry, config_dict)

    def _confirm_skin_cluster_weights_copy(self, source_skin_cluster,
                                           dest_skin_cluster):
        if self.yes_for_all:
            return True
        self.confirm_dialog = ConfirmDialog('You are about to copy skin '
                                            'weights from source '
                                            f'skinCluster:\n'
                                            f'{source_skin_cluster}\nto '
                                            f'destination skinCluster:\n'
                                            f'{dest_skin_cluster}.')
        return self.confirm_dialog.exec_()

    @undoable
    def _skin_action(self,
                     source_skin_cluster: SkinCluster,
                     dest_skin_cluster: SkinCluster,
                     source_geo: Transform,
                     destination_geo: Transform,
                     mirror: MirrorTuple=None):
        config_dict = get_skin_cluster_config_dict(source_skin_cluster, mirror)
        if not dest_skin_cluster:
            joints = config_dict.pop(SkinClusterArg.INFLUENCE)
            dest_skin_cluster = create_skin_cluster(destination_geo, joints,
                                                    **config_dict)
            config_dict[SkinClusterArg.INFLUENCE] = joints
        LOGGER.info(f'{get_(1)}dest_skin_cluster: {dest_skin_cluster}')

        if self._confirm_skin_cluster_weights_copy(source_skin_cluster,
                                                   dest_skin_cluster):
            update_dest_skin_cluster(dest_skin_cluster, config_dict)

            LOGGER.info(f'source_geo: {source_geo}')
            LOGGER.info(f'destination_geo: {destination_geo}')
            LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            LOGGER.info(f'self.surface_association: '
                        f'{self.surface_association}')
            LOGGER.info(f'self.influence_association: '
                        f'{self.influence_association}')
            copy_skin(source_geo,
                      destination_geo,
                      component_selection=None,
                      mirror=mirror,
                      surface_association=self.surface_association,
                      influence_association=self.influence_association)

            # check_weights_copy(source_geo, source_skin_cluster,
            #                    destination_geo, dest_skin_cluster)

    def set_source_geometry_from_selection(self):
        deformable = self.selected_deformable
        self._set_source_geometry(deformable,
                                  self.view.source_skin_cluster_widget)
        self.set_source_item(deformable)

    def set_destination_geometry_from_selection(self):
        # use selected items to get components as well
        deformable_components = self.selected_deformable_components
        geometries = get_related_transforms(deformable_components)
        for item in geometries:
            check_maya_geometry(f'{item}')
        self._set_destination_geometry(geometries,
                                       self.view.dest_skin_cluster_widget,
                                       selected_items=deformable_components)
        self.destination_components = deformable_components

    @undoable
    @show_error_dialog
    def copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        source_item = self.source_item
        source_skin_clusters = self.source_skin_clusters
        source_skin_cluster = pm.PyNode(self.selected_source_skin_cluster)
        dest_items = self.destination_components
        dest_skin_clusters = self.dest_skin_clusters

        dest_skin_cluster = self.selected_destination_skin_cluster
        if dest_skin_cluster:
            dest_skin_cluster = pm.PyNode(dest_skin_cluster)

        assert source_skin_cluster, (f'Expected source_skin_cluster, got: '
                                     f'{source_skin_cluster}')
        assert source_item, f'Expected self.source_item, got: {source_item}'
        assert dest_items, f'Expected dest_items, got: {dest_items}'

        check_type(source_item, Transform)
        check_type(dest_items, list)

        shape_orig = get_shape_orig(source_skin_clusters[0], recursive=True)
        source = SkinClusterTuple(geometry=source_item,
                                  skin_clusters=source_skin_clusters,
                                  skin_cluster=source_skin_cluster)

        source.index = self._prepare_skin_cluster_for_copy_skin(source)
        source.shape_orig = shape_orig

        for geo, components in self.destination_geos.items():
            geometry = pm.PyNode(geo)

            dest = SkinClusterTuple(geometry=geometry,
                                    skin_clusters=dest_skin_clusters,
                                    skin_cluster=dest_skin_cluster)
            dest.index = self._prepare_skin_cluster_for_copy_skin(dest)

            dest_shape_orig = get_shape_orig(dest_skin_clusters[0],
                                             recursive=True)
            dest.shape_orig = dest_shape_orig

            try:
                # copy_skin(source_skin_cluster, dest_skin_cluster, source_item,
                #           component_selection=components)
                self._skin_action(source_skin_cluster, dest_skin_cluster,
                                  source_item, geo)
            except NoSkinClusterError as e:
                LOGGER.warning(str(e))
                confirm_dialog = ConfirmDialog(f'{e}\nWould you like to '
                                               f'create one automatically?')
                if confirm_dialog.exec_():
                    skin_cluster = create_destination_skin_cluster_from_source(
                            source_skin_cluster, geo)
                    self.selected_destination_skin_cluster = skin_cluster
                    copy_skin(source_item,
                              destination_geo=geo,
                              component_selection=components, mirror=None,
                              surface_association=self.surface_association,
                              influence_association=self.influence_association)
            finally:
                if dest.has_many_skin_clusters:
                    self._restore_skin_cluster_after_copy_skin(dest)
                    # check_skin_clusters_order(geometry, dest_skin_clusters)

        if source.has_many_skin_clusters:
            self._restore_skin_cluster_after_copy_skin(source)
            check_skin_clusters_order(source_item, source_skin_clusters)


    def import_skin_weights_on_item(self, skin_data_directory: str, item,
                                    ext: str, remap_dict=None):
        _remap_dict = None
        try:
            self._import_skin_weights_on_item(skin_data_directory, item, ext)
        except MissingInfluencesError as e:
            _remap_dict = self._remap_missing_influences(e)
            if not _remap_dict:
                LOGGER.error(f'Expected a remap_dict for missing influences, '
                             f'got: {_remap_dict}')
                return e

            self._import_skin_weights_on_item(skin_data_directory, item,
                                              ext, remap_dict=_remap_dict)
