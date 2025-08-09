import os
import filecmp
import math

import maya.cmds as cmds
from ... model.biomes_model import BiomesModel
from . import maya_utils, bifrost_utils
from ...plugins.maya import biomes_node
from ...files import maya as maya_files
from ...files import bifrost as bifrost_files
from ... utils import utils as global_utils


class MayaController(object):
    """
    Controller for maya, using bifrost 2.3.1 Plugin
    Used by the view to access model data and doing actions in maya

    Most of the methods have their private siblings,
    where the non-protected will first update the model, then call it's protected sibling method,
    which will update the scene

    For example method "add_biome" is used by the view to add a biome,
    this method will do everything necessary to add a biome in model,
    then will call it's non-protected sibling method "_add_biome",
    which will add necessary content in the scene to add a biome

    Same thing for setters, "set_amount" will update the model with the given value,
    then call "_set_amount" method, which will set the value in maya

    For getters, "get_amount" gets the amount value from the model,
    while "_get_amount" method gets the amount value from the scene
    """
    LAYERS_GROUP_SUFFIX = "_layers"

    def __init__(self, view=None):
        super().__init__()
        self.view = view
        self.model = BiomesModel()
        self.init_model_from_scene()
        self.bifrost_version = "2.3.1"
        self.copied_layers = []  # List of copied layers data
        self.copied_assets = []  # List of copied assets data

    def set_view(self, view):
        self.view = view

    def add_biome(self, biome_name):
        default_layer_name = self.model.DEFAULT_LAYER_NAME
        biome_data = self.model.get_default_biome_data()
        surfaces_shapes = self.get_selected_meshes()
        surfaces_transforms = [cmds.listRelatives(shape, p=True, f=True)[0] for shape in surfaces_shapes]
        for transform in surfaces_transforms:
            transform_name = self._get_object_name_from_path(transform)
            surface_data = self.model.get_default_biome_surface_data(transform_name)
            surface_data["type"] = "additive"
            surface_data["path"] = transform
            biome_data["surfaces"][transform_name] = surface_data

        biome_data = self.model.add_biome(biome_name, biome_data)
        self._add_biome(biome_name, biome_data)
        self.add_layer(biome_name, default_layer_name)

    def add_biome_additive_surfaces(self, biome_name, surfaces_meshes):
        transforms = [cmds.listRelatives(mesh, p=True, f=True)[0] for mesh in surfaces_meshes]
        surfaces_data = {}
        for transform_path in transforms:
            surface_name = self._get_object_name_from_path(transform_path)
            surface_data = self.model.get_default_biome_surface_data(surface_name)
            surface_data = self.model.add_biome_surface(biome_name, surface_name, surface_data)
            surface_data["path"] = transform_path
            surfaces_data[surface_data["name"]] = surface_data
        self._add_biome_surfaces(biome_name, surfaces_data)

    def add_layer_additive_surfaces(self, biome_name, layer_name):
        """
        Called when add surface layer button is clicked in layer surfaces section of ui
        :param biome_name: name of biome
        :param layer_name: name of layer
        """
        meshes = self.get_selected_meshes()
        transforms = [cmds.listRelatives(mesh, p=True, f=True)[0] for mesh in meshes]
        layer_surfaces_data = {}
        for transform_path in transforms:
            surface_name = self._get_object_name_from_path(transform_path)
            surface_data = self.model.get_default_layer_surface_data(surface_name)
            surface_data["path"] = transform_path
            surface_data = self.model.add_layer_surface(biome_name, layer_name, surface_name, surface_data)
            layer_surfaces_data[surface_data["name"]] = surface_data
        self._add_layer_surfaces(biome_name, layer_name, layer_surfaces_data)

    def add_asset_meshes(self, biome_name, layer_name, asset_name):
        meshes = self.get_selected_meshes()
        transforms = [cmds.listRelatives(mesh, p=True, f=True)[0] for mesh in meshes]
        for transform_path in transforms:
            self.model.add_asset_mesh(biome_name, layer_name, asset_name, transform_path)

        self._add_asset_meshes(biome_name, layer_name, asset_name, meshes)

    def remove_biome_surfaces(self, biome_name, surfaces_names):
        removed_surfaces_data = []
        for surface_name in surfaces_names:
            removed_surface_data = self.model.remove_biome_surface(biome_name, surface_name)
            removed_surfaces_data.append(removed_surface_data)
        self._remove_biome_surfaces(biome_name, removed_surfaces_data)

    def remove_layer_surfaces(self, biome_name, layer_name, surfaces_names):
        removed_surfaces_data = []
        for surface_name in surfaces_names:
            removed_surface_data = self.model.remove_layer_surface(biome_name, layer_name, surface_name)
            removed_surfaces_data.append(removed_surface_data)
        self._remove_layer_surfaces(biome_name, layer_name, removed_surfaces_data)

    def remove_asset_meshes(self, biome_name, layer_name, asset_name, meshes_names):
        for mesh_name in meshes_names:
            self.model.remove_asset_mesh(biome_name, layer_name, asset_name, mesh_name)
        self._remove_asset_meshes(biome_name, layer_name, asset_name, meshes_names)

    def add_layer(self, biome_name, layer_name, layer_data=None):
        layer_data = self.model.add_layer(biome_name, layer_name, layer_data)
        self._add_layer(biome_name, layer_data)

        return layer_data

    def get_copied_layers(self):
        return self.copied_layers

    def get_copied_assets(self):
        return self.copied_assets

    def copy_layers(self, biome_name, layers_names):
        self.copied_layers = [self.get_layer_data(biome_name, layer_name).copy() for layer_name in layers_names]

    def paste_layers(self, biome_name):
        pasted_layers_data = []
        for layer_data in self.copied_layers:
            copied_layer_data = layer_data.copy()
            pasted_layer_data = self.add_layer(biome_name, copied_layer_data["name"], copied_layer_data)
            pasted_layers_data.append(pasted_layer_data)
        return pasted_layers_data

    def copy_assets(self, biome_name, layer_name, assets_names):
        self.copied_assets = [self.get_asset_data(biome_name, layer_name, asset_name).copy()
                              for asset_name in assets_names]

    def paste_assets(self, biome_name, layer_name):
        pasted_assets_data = []
        for asset_data in self.copied_assets:
            copied_asset_data = asset_data.copy()
            pasted_asset_data = self.add_asset(biome_name, layer_name, copied_asset_data["name"], copied_asset_data)
            pasted_assets_data.append(pasted_asset_data)
        return pasted_assets_data

    def duplicate_layer(self, biome_name, layer_name):
        layer_data = self.model.duplicate_layer(biome_name, layer_name)
        self._add_layer(biome_name, layer_data)

        return layer_data

    def add_asset(self, biome_name, layer_name, asset_name, asset_data=None):
        asset_data = self.model.add_asset(biome_name, layer_name, asset_name, asset_data)
        if not asset_data["meshes"]:
            meshes = self.get_selected_meshes()
            meshes_transforms = [cmds.listRelatives(mesh, p=True, f=True)[0] for mesh in meshes]
            asset_data["meshes"] = meshes_transforms
        # Pause graph to avoid computation while creating nodes
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        paused = bifrost_utils.pause_graph(layer_graph_path)
        self._add_asset(biome_name, layer_name, asset_data)

        # Set back graph computation
        bifrost_utils.set_pause_graph(layer_graph_path, paused)

        return asset_data

    def add_multi_assets(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        # Pause graph to avoid computation while creating nodes
        paused = bifrost_utils.pause_graph(layer_graph_path)
        for mesh in self.get_selected_meshes():
            transform = cmds.listRelatives(mesh, p=True, f=True)[0]
            asset_name = self._get_object_name_from_path(transform)
            asset_data = self.model.add_asset(biome_name, layer_name, asset_name)
            asset_data["meshes"] = [transform]
            self._add_asset(biome_name, layer_name, asset_data)
        # Set back graph computation
        bifrost_utils.set_pause_graph(layer_graph_path, paused)

    def duplicate_asset(self, biome_name, layer_name, asset_name):
        asset_data = self.model.duplicate_asset(biome_name, layer_name, asset_name)
        self._add_asset(biome_name, layer_name, asset_data)

        return asset_data

    def remove_layer(self, biome_name, layer_name):
        self.model.remove_layer(biome_name, layer_name)
        self._remove_layer(biome_name, layer_name)

    def remove_assets(self, biome_name, layer_name, asset_names):
        for asset_name in asset_names:
            self.remove_asset(biome_name, layer_name, asset_name)

    def remove_asset(self, biome_name, layer_name, asset_name):
        self.model.remove_asset(biome_name, layer_name, asset_name)
        self._remove_asset(biome_name, layer_name, asset_name)

    def set_layer_visibility(self, biome_name, layer_name, visibility):
        self.model.set_layer_visibility(biome_name, layer_name, visibility)
        self._set_layer_visibility(biome_name, layer_name, visibility)

    def set_asset_visibility(self, biome_name, layer_name, asset_name, visibility):
        self.model.set_asset_visibility(biome_name, layer_name, asset_name, visibility)
        self._set_asset_visibility(biome_name, layer_name, asset_name, visibility)

    def check_biome_name(self, biome_name):
        """
        Called by the view to check if the biome name is available
        Checks if a biome with this name already exist and if another node in maya clashes with this name
        :param biome_name:
        :return: error message if the biome name is not available, else return None
        :rtype: str or None
        """
        message = None
        if self.model.biome_exists(biome_name):
            message = "Biome '{}' already exists".format(biome_name)
        elif cmds.objExists("{}{}".format(self._get_biomes_location(), biome_name)):
            message = "An object '{}' already exists in Maya".format(biome_name)
        return message

    def assert_selection_for_biome_creation(self):
        """
        Make sure selected objects are of type mesh and selecion is not empty
        :return: error message if assertion faile, else None
        :rtype: str or None
        """
        if not self.get_selected_meshes():
            return "Select at least one mesh first"

    def assert_selection_for_asset_creation(self):
        if not self.get_selected_meshes():
            return "Select at least one mesh first"

    def rename_biome(self, biome_name, new_biome_name):
        """
        Renames the given biome
        Fix the name for maya if it contains invalid characters
        Also checks with the model if nothing is clashing, if so makes it unique
        :param str biome_name: name of the biome to rename
        :param str new_biome_name: new name for the biome
        :return: new biome name
        :rtype: str
        """
        self.model.rename_biome(biome_name, new_biome_name)
        self._rename_biome(biome_name, new_biome_name)

    def rename_layer(self, biome_name, layer_name, new_layer_name):
        """
        Renames the given layer from the given biome
        Fix the name for maya if it contains invalid characters
        Also checks with the model if nothing is clashing, if so makes it unique
        :param str biome_name: name of biome
        :param str layer_name: name of the layer to rename
        :param str new_layer_name: new name for the layer
        :return: new layer name
        :rtype: str

        """
        new_layer_data = self.model.rename_layer(biome_name, layer_name, new_layer_name)
        new_layer_transform_name = self._get_layer_transform_name(biome_name, new_layer_data["name"])
        layer_path = self._get_layer_transform_path(biome_name, layer_name)
        cmds.rename(layer_path, new_layer_transform_name)
        return new_layer_name

    def rename_asset(self, biome_name, layer_name, asset_name, new_asset_name):
        """
        Renames the given asset
        Fix the name for maya if it contains invalid characters
        Also checks with the model if nothing is clashing, if so makes it unique
        :param str biome_name: name of layer's biome
        :param str layer_name: name of asset's layer
        :param str asset_name: name of asset to rename
        :param str new_asset_name: new name for the asset
        :return: new asset name
        :rtype: str
        """
        new_asset_data = self.model.rename_asset(biome_name, layer_name, asset_name, new_asset_name)
        new_asset_name = new_asset_data["name"]
        self._rename_asset(biome_name, layer_name, asset_name, new_asset_name)
        return new_asset_name

    def get_new_layer_path(self):
        maya_files_folder_path = os.path.dirname(maya_files.__file__)
        return os.path.join(maya_files_folder_path, self.bifrost_version, "new_layer.ma")

    def get_available_cameras(self):
        cameras = cmds.ls(type="camera")
        return [cmds.listRelatives(camera, p=True)[0] for camera in cameras]

    def get_biomes_names(self):
        return self.model.get_biomes_names()

    def get_biome_surfaces_data(self, biome_name):
        return self.model.get_biome_surfaces_data(biome_name)

    def get_biome_surface_data(self, biome_name, surface_name):
        return self.model.get_biome_surface_data(biome_name, surface_name)

    def get_layer_surfaces_data(self, biome_name, layer_name):
        return self.model.get_layer_surfaces_data(biome_name, layer_name)

    def get_layer_surface_data(self, biome_name, layer_name, surface_name):
        return self.model.get_layer_surface_data(biome_name, layer_name, surface_name)

    def get_asset_meshes(self, biome_name, layer_name, asset_name):
        return self.model.get_asset_meshes(biome_name, layer_name, asset_name)

    def get_asset_display(self, biome_name, layer_name, asset_name):
        return self.model.get_asset_display(biome_name, layer_name, asset_name)

    def get_default_layer_name(self):
        return self.model.DEFAULT_LAYER_NAME

    def get_default_asset_name(self):
        selected = cmds.ls(sl=True)
        if not selected:
            return self.model.DEFAULT_ASSET_NAME
        else:
            return self._get_object_name_from_path(selected[0])

    def get_layers_data(self, biome_name):
        return self.model.get_layers_data(biome_name)

    def get_layer_data(self, biome_name, layer_name):
        return self.model.get_layer_data(biome_name, layer_name)

    def get_asset_data(self, biome_name, layer_name, asset_name):
        return self.model.get_asset_data(biome_name, layer_name, asset_name)

    def get_assets_data(self, biome_name, layer_name):
        return self.model.get_assets_data(biome_name, layer_name)

    def get_scattering_data(self, biome_name, layer_name):
        return self.model.get_scattering_data(biome_name, layer_name)

    def get_transforms_data(self, biome_name, layer_name):
        return self.model.get_layer_transforms_data(biome_name, layer_name)

    def get_mask_data(self, biome_name, layer_name):
        return self.model.get_mask_data(biome_name, layer_name)

    def get_asset_arnold_data(self, biome_name, layer_name, asset_name):
        return self.model.get_asset_arnold_data(biome_name, layer_name, asset_name)

    def get_scatter_mode(self, biome_name, layer_name):
        return self.model.get_scatter_mode(biome_name, layer_name)

    def get_amount_mode(self, biome_name, layer_name):
        return self.model.get_amount_mode(biome_name, layer_name)

    def get_amount(self, biome_name, layer_name):
        return self.model.get_amount(biome_name, layer_name)

    def get_max_amount(self, biome_name, layer_name):
        return self.model.get_max_amount(biome_name, layer_name)

    def get_seed(self, biome_name, layer_name):
        return self.model.get_seed(biome_name, layer_name)

    def get_cull_overlapping(self, biome_name, layer_name):
        return self.model.get_cull_overlapping(biome_name, layer_name)

    def get_overlapping_radius(self, biome_name, layer_name):
        return self.model.get_overlapping_radius(biome_name, layer_name)

    def get_viewport_display(self, biome_name, layer_name):
        return self.model.get_viewport_display(biome_name, layer_name)

    def get_frustum_culling(self, biome_name, layer_name):
        return self.model.get_frustum_culling(biome_name, layer_name)

    def get_camera(self, biome_name, layer_name):
        return self.model.get_camera(biome_name, layer_name)

    def get_frustum_offset(self, biome_name, layer_name):
        return self.model.get_frustum_offset(biome_name, layer_name)

    def get_frustum_display(self, biome_name, layer_name):
        return self.model.get_frustum_display(biome_name, layer_name)

    def get_layer_translate_enabled(self, biome_name, layer_name):
        return self.model.get_layer_translate_enabled(biome_name, layer_name)

    def get_layer_translate_min(self, biome_name, layer_name):
        return self.model.get_layer_translate_min(biome_name, layer_name)

    def get_layer_translate_max(self, biome_name, layer_name):
        return self.model.get_layer_translate_max(biome_name, layer_name)

    def get_layer_rotate_enabled(self, biome_name, layer_name):
        return self.model.get_layer_rotate_enabled(biome_name, layer_name)

    def get_layer_rotate_min(self, biome_name, layer_name):
        return self.model.get_layer_rotate_min(biome_name, layer_name)

    def get_layer_rotate_max(self, biome_name, layer_name):
        return self.model.get_layer_rotate_max(biome_name, layer_name)

    def get_layer_scale_enabled(self, biome_name, layer_name):
        return self.model.get_layer_scale_enabled(biome_name, layer_name)

    def get_layer_scale_min_uniform(self, biome_name, layer_name):
        return self.model.get_layer_scale_min_uniform(biome_name, layer_name)

    def get_layer_scale_max_uniform(self, biome_name, layer_name):
        return self.model.get_layer_scale_max_uniform(biome_name, layer_name)

    def get_layer_scale_min(self, biome_name, layer_name):
        return self.model.get_layer_scale_min(biome_name, layer_name)

    def get_layer_scale_max(self, biome_name, layer_name):
        return self.model.get_layer_scale_max(biome_name, layer_name)

    # SURFACES

    def set_biome_surface_additive(self, biome_name, surface_name):
        self.model.set_biome_surface_additive(biome_name, surface_name)
        surface_data = self.model.get_biome_surface_data(biome_name, surface_name)
        self._set_biome_surface_additive(biome_name, surface_data)

    def set_biome_surface_subtractive(self, biome_name, surface_name):
        self.model.set_biome_surface_subtractive(biome_name, surface_name)
        surface_data = self.model.get_biome_surface_data(biome_name, surface_name)
        self._set_biome_surface_subtractive(biome_name, surface_data)

    def set_layer_surface_additive(self, biome_name, layer_name, surface_name):
        self.model.set_layer_surface_additive(biome_name, layer_name, surface_name)
        surface_data = self.model.get_layer_surface_data(biome_name, layer_name, surface_name)
        self._set_layer_surface_additive(biome_name, layer_name, surface_data)

    def set_layer_surface_subtractive(self, biome_name, layer_name, surface_name):
        self.model.set_layer_surface_subtractive(biome_name, layer_name, surface_name)
        surface_data = self.model.get_layer_surface_data(biome_name, layer_name, surface_name)
        self._set_layer_surface_subtractive(biome_name, layer_name, surface_data)

    def get_biome_surface_falloff(self, biome_name, surface_name):
        return self.model.get_biome_surface_falloff(biome_name, surface_name)

    def get_biome_surface_falloff_radius(self, biome_name, surface_name):
        return self.model.get_biome_surface_falloff_radius(biome_name, surface_name)

    def get_layer_surface_falloff(self, biome_name, layer_name, surface_name):
        return self.model.get_layer_surface_falloff(biome_name, layer_name, surface_name)

    def get_layer_surface_falloff_radius(self, biome_name, layer_name, surface_name):
        return self.model.get_layer_surface_falloff_radius(biome_name, layer_name, surface_name)

    def set_biome_surfaces_falloff(self, biome_name, surfaces_names, value):
        for surface_name in surfaces_names:
            self.model.set_biome_surface_falloff(biome_name, surface_name, value)
            self._set_biome_surface_falloff(biome_name, surface_name, value)

    def set_biome_surfaces_falloff_radius(self, biome_name, surfaces_names, value):
        for surface_name in surfaces_names:
            self.model.set_biome_surface_falloff_radius(biome_name, surface_name, value)
            self._set_biome_surface_falloff_radius(biome_name, surface_name, value)

    def set_layer_surfaces_falloff(self, biome_name, layer_name, surfaces_names, value):
        for surface_name in surfaces_names:
            self.model.set_layer_surface_falloff(biome_name, layer_name, surface_name, value)
            self._set_layer_surface_falloff(biome_name, layer_name, surface_name, value)

    def set_layer_surfaces_falloff_radius(self, biome_name, layer_name, surfaces_names, value):
        for surface_name in surfaces_names:
            self.model.set_layer_surface_falloff_radius(biome_name, layer_name, surface_name, value)
            self._set_layer_surface_falloff_radius(biome_name, layer_name, surface_name, value)

    #  SCATTERING

    def set_scatter_mode(self, biome_name, layer_name, index):
        self.model.set_scatter_mode(biome_name, layer_name, index)
        self._set_scatter_mode(biome_name, layer_name, index)

    def set_amount_mode(self, biome_name, layer_name, index):
        self.model.set_amount_mode(biome_name, layer_name, index)
        self._set_amount_mode(biome_name, layer_name, index)

    def set_amount(self, biome_name, layer_name, value):
        self.model.set_amount(biome_name, layer_name, value)
        self._set_amount(biome_name, layer_name, value)

    def set_max_amount(self, biome_name, layer_name, value):
        self.model.set_max_amount(biome_name, layer_name, value)
        self._set_max_amount(biome_name, layer_name, value)

    def set_seed(self, biome_name, layer_name, value):
        self.model.set_seed(biome_name, layer_name, value)
        self._set_seed(biome_name, layer_name, value)

    def set_cull_overlapping(self, biome_name, layer_name, value):
        self.model.set_cull_overlapping(biome_name, layer_name, value)
        self._set_cull_overlapping(biome_name, layer_name, value)

    def set_overlapping_radius(self, biome_name, layer_name, value):
        self.model.set_overlapping_radius(biome_name, layer_name, value)
        self._set_overlapping_radius(biome_name, layer_name, value)

    def set_viewport_display(self, biome_name, layer_name, value):
        self.model.set_viewport_display(biome_name, layer_name, value)
        self._set_viewport_display(biome_name, layer_name, value)

    def set_frustum_culling(self, biome_name, layer_name, value):
        self.model.set_frustum_culling(biome_name, layer_name, value)
        self._set_frustum_culling(biome_name, layer_name, value)

    def set_camera(self, biome_name, layer_name, value):
        self.model.set_camera(biome_name, layer_name, value)
        self._set_camera(biome_name, layer_name, value)

    def set_frustum_offset(self, biome_name, layer_name, value):
        self.model.set_frustum_offset(biome_name, layer_name, value)
        self._set_frustum_offset(biome_name, layer_name, value)

    def set_display_frustum(self, biome_name, layer_name, value):
        self.model.set_frustum_display(biome_name, layer_name, value)
        self._set_frustum_display(biome_name, layer_name, value)

    # MASK SETTINGS

    def get_spatial_gradient(self, biome_name, layer_name):
        return self.model.get_spatial_gradient(biome_name, layer_name)

    def get_spatial_gradient_cull(self, biome_name, layer_name):
        return self.model.get_spatial_gradient_cull(biome_name, layer_name)

    def get_spatial_gradient_scale(self, biome_name, layer_name):
        return self.model.get_spatial_gradient_scale(biome_name, layer_name)

    def get_noise_enabled(self, biome_name, layer_name):
        return self.model.get_noise_enabled(biome_name, layer_name)

    def get_noise_display(self, biome_name, layer_name):
        return self.model.get_noise_display(biome_name, layer_name)

    def get_magnitude(self, biome_name, layer_name):
        return self.model.get_magnitude(biome_name, layer_name)

    def get_num_frequencies(self, biome_name, layer_name):
        return self.model.get_num_frequencies(biome_name, layer_name)

    def get_frequency(self, biome_name, layer_name):
        return self.model.get_frequency(biome_name, layer_name)

    def get_ratio(self, biome_name, layer_name):
        return self.model.get_ratio(biome_name, layer_name)

    def get_frequency_ratio(self, biome_name, layer_name):
        return self.model.get_frequency_ratio(biome_name, layer_name)

    def get_time(self, biome_name, layer_name):
        return self.model.get_time(biome_name, layer_name)

    def get_time_ratio(self, biome_name, layer_name):
        return self.model.get_time_ratio(biome_name, layer_name)

    def get_noise_seed(self, biome_name, layer_name):
        return self.model.get_noise_seed(biome_name, layer_name)

    def set_spatial_gradient(self, biome_name, layer_name, value):
        self.model.set_spatial_gradient(biome_name, layer_name, value)
        self._set_spatial_gradient(biome_name, layer_name, value)

    def set_spatial_gradient_cull(self, biome_name, layer_name, value):
        self.model.set_spatial_gradient_cull(biome_name, layer_name, value)
        self._set_spatial_gradient_cull(biome_name, layer_name, value)

    def set_spatial_gradient_scale(self, biome_name, layer_name, value):
        self.model.set_spatial_gradient_scale(biome_name, layer_name, value)
        self._set_spatial_gradient_scale(biome_name, layer_name, value)

    def set_noise_enabled(self, biome_name, layer_name, value):
        self.model.set_noise_enabled(biome_name, layer_name, value)
        self._set_noise_enabled(biome_name, layer_name, value)

    def set_noise_display(self, biome_name, layer_name, value):
        self.model.set_noise_display(biome_name, layer_name, value)
        self._set_noise_display(biome_name, layer_name, value)

    def set_magnitude(self, biome_name, layer_name, value):
        self.model.set_magnitude(biome_name, layer_name, value)
        self._set_magnitude(biome_name, layer_name, value)

    def set_num_frequencies(self, biome_name, layer_name, value):
        self.model.set_num_frequencies(biome_name, layer_name, value)
        self._set_num_frequencies(biome_name, layer_name, value)

    def set_frequency(self, biome_name, layer_name, value):
        self.model.set_frequency(biome_name, layer_name, value)
        self._set_frequency(biome_name, layer_name, value)

    def set_ratio(self, biome_name, layer_name, value):
        self.model.set_ratio(biome_name, layer_name, value)
        self._set_ratio(biome_name, layer_name, value)

    def set_frequency_ratio(self, biome_name, layer_name, value):
        self.model.set_frequency_ratio(biome_name, layer_name, value)
        self._set_frequency_ratio(biome_name, layer_name, value)

    def set_time(self, biome_name, layer_name, value):
        self.model.set_time(biome_name, layer_name, value)
        self._set_time(biome_name, layer_name, value)

    def set_time_ratio(self, biome_name, layer_name, value):
        self.model.set_time_ratio(biome_name, layer_name, value)
        self._set_time_ratio(biome_name, layer_name, value)

    def set_noise_seed(self, biome_name, layer_name, value):
        self.model.set_noise_seed(biome_name, layer_name, value)
        self._set_noise_seed(biome_name, layer_name, value)

    # ASSET SETTINGS

    def set_assets_probability(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.set_asset_probability(biome_name, layer_name, asset_name, value)

    def set_asset_probability(self, biome_name, layer_name, asset_name, value):
        self.model.set_asset_probability(biome_name, layer_name, asset_name, value)
        self._set_asset_probability(biome_name, layer_name, asset_name, value)

    def set_asset_display(self, biome_name, layer_name, asset_name, value):
        self.model.set_asset_display(biome_name, layer_name, asset_name, value)
        self._set_asset_display(biome_name, layer_name, asset_name, value)

    def set_layer_translate_enabled(self, biome_name, layer_name, enabled):
        self.model.set_layer_translate_enabled(biome_name, layer_name, enabled)
        self._set_layer_translate_enabled(biome_name, layer_name, enabled)

    def set_layer_translate_min(self, biome_name, layer_name, vector):
        self.model.set_layer_translate_min(biome_name, layer_name, vector)
        self._set_layer_translate_min(biome_name, layer_name, vector)

    def set_layer_translate_max(self, biome_name, layer_name, vector):
        self.model.set_layer_translate_max(biome_name, layer_name, vector)
        self._set_layer_translate_max(biome_name, layer_name, vector)

    def set_layer_rotate_enabled(self, biome_name, layer_name, enabled):
        self.model.set_layer_rotate_enabled(biome_name, layer_name, enabled)
        self._set_layer_rotate_enabled(biome_name, layer_name, enabled)

    def set_layer_rotate_min(self, biome_name, layer_name, vector):
        self.model.set_layer_rotate_min(biome_name, layer_name, vector)
        self._set_layer_rotate_min(biome_name, layer_name, vector)

    def set_layer_rotate_max(self, biome_name, layer_name, vector):
        self.model.set_layer_rotate_max(biome_name, layer_name, vector)
        self._set_layer_rotate_max(biome_name, layer_name, vector)

    def set_layer_scale_enabled(self, biome_name, layer_name, enabled):
        self.model.set_layer_scale_enabled(biome_name, layer_name, enabled)
        self._set_layer_scale_enabled(biome_name, layer_name, enabled)

    def set_layer_scale_uniform(self, biome_name, layer_name, uniform):
        self.model.set_layer_scale_uniform(biome_name, layer_name, uniform)
        self._set_layer_scale_uniform(biome_name, layer_name, uniform)

    def set_layer_scale_min_uniform(self, biome_name, layer_name, value):
        self.model.set_layer_scale_min_uniform(biome_name, layer_name, value)
        self._set_layer_scale_min_uniform(biome_name, layer_name, value)

    def set_layer_scale_max_uniform(self, biome_name, layer_name, value):
        self.model.set_layer_scale_max_uniform(biome_name, layer_name, value)
        self._set_layer_scale_max_uniform(biome_name, layer_name, value)

    def set_layer_scale_min(self, biome_name, layer_name, vector):
        self.model.set_layer_scale_min(biome_name, layer_name, vector)
        self._set_layer_scale_min(biome_name, layer_name, vector)

    def set_layer_scale_max(self, biome_name, layer_name, vector):
        self.model.set_layer_scale_max(biome_name, layer_name, vector)
        self._set_layer_scale_max(biome_name, layer_name, vector)

    def set_subdiv_type(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_type(biome_name, layer_name, asset_name, value)
            self._set_subdiv_type(biome_name, layer_name, asset_name, value)

    def set_subdiv_iterations(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_iterations(biome_name, layer_name, asset_name, value)
            self._set_subdiv_iterations(biome_name, layer_name, asset_name, value)

    def set_subdiv_adaptive_error(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_adaptive_error(biome_name, layer_name, asset_name, value)
            self._set_subdiv_adaptive_error(biome_name, layer_name, asset_name, value)

    def set_subdiv_adaptive_metric(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_adaptive_metric(biome_name, layer_name, asset_name, value)
            self._set_subdiv_adaptive_metric(biome_name, layer_name, asset_name, value)

    def set_subdiv_adaptive_space(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_adaptive_space(biome_name, layer_name, asset_name, value)
            self._set_subdiv_adaptive_space(biome_name, layer_name, asset_name, value)

    def set_subdiv_frustum_ignore(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_frustum_ignore(biome_name, layer_name, asset_name, value)
            self._set_subdiv_frustum_ignore(biome_name, layer_name, asset_name, value)

    def set_subdiv_uv_smoothing(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_uv_smoothing(biome_name, layer_name, asset_name, value)
            self._set_subdiv_uv_smoothing(biome_name, layer_name, asset_name, value)

    def set_subdiv_smooth_derivs(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_subdiv_smooth_derivs(biome_name, layer_name, asset_name, value)
            self._set_subdiv_smooth_derivs(biome_name, layer_name, asset_name, value)

    def set_displacement_padding(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_displacement_padding(biome_name, layer_name, asset_name, value)
            self._set_displacement_padding(biome_name, layer_name, asset_name, value)

    def set_displacement_height(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_displacement_height(biome_name, layer_name, asset_name, value)
            self._set_displacement_height(biome_name, layer_name, asset_name, value)

    def set_displacement_zero_value(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_displacement_zero_value(biome_name, layer_name, asset_name, value)
            self._set_displacement_zero_value(biome_name, layer_name, asset_name, value)

    def set_displacement_autobump(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_displacement_autobump(biome_name, layer_name, asset_name, value)
            self._set_displacement_autobump(biome_name, layer_name, asset_name, value)

    def set_displacement_visibility(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_displacement_autobump_visibility(biome_name, layer_name, asset_name, value)
            self._set_displacement_visibility(biome_name, layer_name, asset_name, value)

    def set_normals_smoothing(self, biome_name, layer_name, asset_names, value):
        for asset_name in asset_names:
            self.model.set_normals_smoothing(biome_name, layer_name, asset_name, value)
            self._set_normals_smoothing(biome_name, layer_name, asset_name, value)

    def get_layer_transforms_data(self, biome_name, layer_name):
        return self.model.get_layer_transforms_data(biome_name, layer_name)

    def init_model_from_scene(self):
        """
        Initializes model with scene data
        """
        self.model.reset_biomes_data()
        for biome_node in cmds.ls(type=biomes_node.BiomesNode.TYPE_NAME):
            biome_transform_path = cmds.listRelatives(biome_node, p=True, f=True)[0]
            biome_name = biome_transform_path.split("|")[-1]
            layers_transforms_path = self._get_layers_transforms_paths_for_biome(biome_transform_path)

            biome_data = self.model.get_default_biome_data()
            biome_data["surfaces"] = self._get_biome_surfaces_data(biome_name)
            for layer_transform_path in layers_transforms_path:
                layer_name = self._get_object_name_from_path(layer_transform_path)
                if biome_name in layer_name:
                    layer_name = layer_name[len(biome_name) + 1:]
                layer_data = self._get_layer_data(biome_name, layer_name)
                biome_data["layers"][layer_data["name"]] = layer_data
            self.model.add_biome(biome_name, biome_data)

    def get_selected_meshes(self):
        """
        Gets the selected meshes
        If a transform is selected, gets all of the meshes it contains recursively
        :return: list of selected meshes
        :rtype: list[str]
        """
        selection = cmds.ls(sl=True, l=True)
        meshes = []
        for obj in selection:
            if cmds.objectType(obj) == "mesh":
                meshes.append(obj)
            shape_transforms = set()
            for child in cmds.listRelatives(obj, ad=True, f=True) or []:
                if cmds.objectType(child) == "mesh":
                    transform = cmds.listRelatives(child, p=True, f=True)
                    if transform:
                        shape_transforms.update(transform)
            for shape_transform in shape_transforms:
                meshes.append(cmds.listRelatives(shape_transform, s=True, f=True)[0])
        return meshes

    # --- PRIVATE ---

    def _add_biome(self, biome_name, biome_data):
        """
        Adds a biome in maya
        :param biome_name: name of biome
        """
        biome_transform_dag_path = "{}{}".format(self._get_biomes_location(), biome_name)
        cmds.group(name=biome_name, em=True, w=True)
        cmds.createNode(
            biomes_node.BiomesNode.TYPE_NAME,
            name="{}_{}".format(biome_name, biomes_node.BiomesNode.TYPE_NAME),
            parent=biome_transform_dag_path
        )
        # Add surfaces groups
        cmds.group(name=self._get_surfaces_group_name(), em=True, parent=biome_transform_dag_path)

        # Add surfaces maya nodes
        self._add_biome_surfaces_maya_nodes(biome_name, biome_data["surfaces"])

        # Add Layers group
        cmds.group(name=self._get_layers_group_name(biome_name), parent=biome_transform_dag_path, em=True)

    def _add_biome_surfaces_maya_nodes(self, biome_name, surfaces_data):
        for surface_data in surfaces_data.values():
            self._add_biome_surface_maya_node(biome_name, surface_data)

    def _add_biome_surface_maya_node(self, biome_name, surface_data):
        biome_surfaces_group_path = self._get_biome_surfaces_group_path(biome_name)
        surface_name = surface_data["name"]

        cmds.group(name=surface_name, em=True, parent=biome_surfaces_group_path)
        surface_path = self._get_biome_surface_path(biome_name, surface_name)
        self._add_surface_attributes(surface_path)
        self._set_surface_attributes(surface_path, surface_data)

    def _add_layer_surfaces_maya_nodes(self, biome_name, layer_name, surfaces_data):
        for surface_data in surfaces_data.values():
            self._add_layer_surface_maya_node(biome_name, layer_name, surface_data)

    def _add_layer_surface_maya_node(self, biome_name, layer_name, surface_data):
        layer_surfaces_group_path = self._get_layer_surfaces_group_path(biome_name, layer_name)
        surface_name = surface_data["name"]

        cmds.group(name=surface_name, em=True, parent=layer_surfaces_group_path)
        surface_path = self._get_biome_surface_path(biome_name, surface_name)
        self._add_surface_attributes(surface_path)
        self._set_surface_attributes(surface_path, surface_data)

    def _add_biome_surface(self, biome_name, surface_data):
        surface_name = surface_data["name"]

        # Create group that represent the surface in maya
        biome_surfaces_group_path = self._get_biome_surfaces_group_path(biome_name)
        cmds.group(name=surface_name, em=True, parent=biome_surfaces_group_path)
        surface_path = self._get_biome_surface_path(biome_name, surface_name)

        # Add and set maya attributes
        self._add_surface_attributes(surface_path)
        self._set_surface_attributes(surface_path, surface_data)

    def _add_biome_surfaces(self, biome_name, surfaces_data):
        for layer_path in self._get_layers_transforms_paths_for_biome(biome_name):
            layer_name = self._get_layer_name_from_transform_path(biome_name, layer_path)
            for surface_data in surfaces_data.values():
                self._add_biome_surface(biome_name, surface_data)
                self._add_biome_surface_for_layer(biome_name, layer_name, surface_data)

    def _add_biome_surfaces_for_layer(self, biome_name, layer_name, surfaces_data):
        for surface_data in surfaces_data.values():
            self._add_biome_surface_for_layer(biome_name, layer_name, surface_data)

    def _add_biome_surface_for_layer(self, biome_name, layer_name, surface_data):

        surface_name = surface_data["name"]
        surface_type = surface_data["type"]

        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        # Add bifrost surface subtractive node
        subtract_surface_node_name = self._get_biome_subtractive_surface_node_name(surface_name)

        bifrost_utils.add_subtract_surface(
            layer_graph_path,
            subtract_surface_node_name
        )

        self._add_biome_surface_bifrost_input_node(biome_name, layer_name, surface_data)
        if surface_type == "additive":
            self._set_biome_bifrost_surface_additive(biome_name, layer_name, surface_name)
        else:
            self._set_biome_bifrost_surface_subtractive(biome_name, layer_name, surface_name)

    def _add_layer_surfaces(self, biome_name, layer_name, surfaces_data):
        for surface_data in surfaces_data.values():
            self._add_layer_surface(biome_name, layer_name, surface_data)

    def _add_layer_surface(self, biome_name, layer_name, surface_data):
        surface_name = surface_data["name"]
        surface_type = surface_data["type"]
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        # Create group that represent the surface in maya
        layer_surfaces_group_path = self._get_layer_surfaces_group_path(biome_name, layer_name)
        cmds.group(name=surface_name, em=True, parent=layer_surfaces_group_path)
        surface_path = self._get_layer_surface_path(biome_name, layer_name, surface_name)

        # Add and set maya attributes
        self._add_surface_attributes(surface_path)
        self._set_surface_attributes(surface_path, surface_data)

        # Add bifrost surface input node
        self._add_layer_surface_bifrost_input_node(biome_name, layer_name, surface_data)

        # Add bifrost surface subtractive node
        subtract_surface_node_name = self._get_layer_subtractive_surface_node_name(surface_name)
        bifrost_utils.add_subtract_surface(
            layer_graph_path,
            subtract_surface_node_name
        )

        if surface_type == "additive":
            self._set_layer_bifrost_surface_additive(biome_name, layer_name, surface_name)
        else:
            self._set_layer_bifrost_surface_subtractive(biome_name, layer_name, surface_name)

    def _add_biome_surface_bifrost_input_node(self, biome_name, layer_name, surface_data):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surface_name = surface_data["name"]
        surface_mesh_path = surface_data["path"]
        input_node_name = self._get_biome_surface_input_node_name(surface_name)
        bifrost_utils.add_input_node(layer_graph_path, input_node_name)
        bifrost_utils.add_input_path(layer_graph_path, input_node_name, surface_mesh_path, port_name=surface_name)

    def _add_layer_surface_bifrost_input_node(self, biome_name, layer_name, surface_data):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surface_name = surface_data["name"]
        surface_mesh_path = surface_data["path"]

        input_node_name = self._get_layer_surface_input_node_name(surface_name)
        bifrost_utils.add_input_node(layer_graph_path, input_node_name)
        bifrost_utils.add_input_path(layer_graph_path, input_node_name, surface_mesh_path, port_name=surface_name)

    def _set_biome_bifrost_surface_additive(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surface_input_name = self._get_biome_surface_input_node_name(surface_name)
        bifrost_utils.disconnect_port(layer_graph_path, surface_input_name, surface_name)
        bifrost_utils.connect_nodes(
            layer_graph_path,
            surface_input_name,
            self._get_additive_surfaces_array_node_name()
        )

    def _set_biome_bifrost_surface_subtractive(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surface_input_name = self._get_biome_surface_input_node_name(surface_name)
        bifrost_utils.disconnect_port(layer_graph_path, surface_input_name, surface_name)
        subtract_node_name = self._get_biome_subtractive_surface_node_name(surface_name)
        self._set_bifrost_surface_subtractive(layer_graph_path, surface_input_name, subtract_node_name, surface_name)

    def _set_layer_bifrost_surface_additive(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(
            biome_name,
            layer_name
        )

        surface_input_name = self._get_layer_surface_input_node_name(surface_name)
        surface_data = self.model.get_layer_surface_data(biome_name, layer_name, surface_name)
        self._disconnect_bifrost_subtractive_surface_node(biome_name, layer_name, surface_data)

        bifrost_utils.connect_nodes(
            layer_graph_path,
            surface_input_name,
            self._get_additive_surfaces_array_node_name()
        )

    def _set_layer_bifrost_surface_subtractive(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surface_input_name = self._get_layer_surface_input_node_name(surface_name)
        bifrost_utils.disconnect_port(layer_graph_path, surface_input_name, surface_name)
        subtract_node_name = self._get_layer_subtractive_surface_node_name(surface_name)
        self._set_bifrost_surface_subtractive(layer_graph_path, surface_input_name, subtract_node_name, surface_name)

    def _set_bifrost_surface_subtractive(self, layer_graph_path, surface_input_name, subtract_node_name, surface_name):

        bifrost_utils.connect_ports(
            layer_graph_path,
            "/surface_instances.output",
            "/{}.instances".format(subtract_node_name)
        )

        bifrost_utils.connect_ports(
            layer_graph_path,
            "/{}.{}".format(surface_input_name, surface_name),
            "/{}.geometry".format(subtract_node_name)
        )
        bifrost_utils.connect_ports(
            layer_graph_path,
            "/{}.delete_indices".format(subtract_node_name),
            "/point_indices_to_remove.{}_remove".format(surface_name)
        )

        bifrost_utils.connect_ports(
            layer_graph_path,
            "/{}.scale_values".format(subtract_node_name),
            "/multiply_surfaces_scale_falloff.{}_scales".format(surface_name)
        )

    def _get_biome_surface_input_node_name(self, surface_name):
        return "BIOME_{}_input".format(surface_name)

    def _get_layer_surface_input_node_name(self, surface_name):
        return "LAYER_{}_input".format(surface_name)

    def _get_surface_types_dict(self):
        return {
            "additive": 0,
            "subtractive": 1
        }

    def _add_surface_attributes(self, surface_path):
        cmds.addAttr(
            surface_path,
            ln=self._get_surface_path_attribute_name(),
            at="message")

        cmds.addAttr(
            surface_path,
            ln="type",
            at="enum",
            en="additive:subtractive",
            k=True
        )

    def _set_surface_attributes(self, surface_path, surface_data):
        surface_mesh_path = surface_data["path"]
        surface_type = surface_data["type"]
        self._set_surface_mesh_path_attribute(surface_path, surface_mesh_path)
        self._set_surface_type_attribute(surface_path, surface_type)

    def _set_surface_mesh_path_attribute(self, surface_path, mesh_path):
        cmds.connectAttr("{}.message".format(mesh_path),
                         "{}.{}".format(surface_path, self._get_surface_path_attribute_name()), force=True)

    def _set_surface_type_attribute(self, surface_path, surface_type):
        cmds.setAttr("{}.type".format(surface_path), self._get_surface_types_dict()[surface_type])

    def _get_surface_path_attribute_name(self):
        return "path"

    def _setup_subtractive_surface(self, graph_path, surface_name, surface_mesh_path, surface_input_name):

        bifrost_utils.add_input_node(graph_path, surface_input_name)

        subtract_surface_node = bifrost_utils.add_subtract_surface(
            graph_path,
            "{}_subtract_surface".format(surface_name)
        )

        bifrost_utils.add_input_path(
            graph_path,
            surface_input_name,
            surface_mesh_path,
            port_name=surface_name
        )

        bifrost_utils.connect_ports(
            graph_path,
            "/surface_instances.output",
            "/{}.instances".format(subtract_surface_node)
        )

        bifrost_utils.connect_ports(
            graph_path,
            "/{}.{}".format(surface_input_name, surface_name),
            "/{}.geometry".format(subtract_surface_node)
        )
        bifrost_utils.connect_ports(
            graph_path,
            "/{}.delete_indices".format(subtract_surface_node),
            "/point_indices_to_remove.{}_remove".format(surface_name)
        )

        bifrost_utils.connect_ports(
            graph_path,
            "/{}.scale_values".format(subtract_surface_node),
            "/multiply_surfaces_scale_falloff.{}_scales".format(surface_name)
        )

    def _set_biome_surface_additive(self, biome_name, surface_data):
        surface_name = surface_data["name"]

        surface_path = self._get_biome_surface_path(biome_name, surface_name)
        self._set_surface_type_attribute(surface_path, "additive")

        for layer_transform_path in self._get_layers_transforms_paths_for_biome(biome_name):
            layer_name = self._get_layer_name_from_transform_path(biome_name, layer_transform_path)
            self._disconnect_bifrost_subtractive_surface_node(biome_name, layer_name, surface_data)
            self._set_biome_bifrost_surface_additive(biome_name, layer_name, surface_name)

    def _set_biome_surface_subtractive(self, biome_name, surface_data):
        surface_name = surface_data["name"]
        surface_path = self._get_biome_surface_path(biome_name, surface_name)
        self._set_surface_type_attribute(surface_path, "subtractive")

        for layer_transform_path in self._get_layers_transforms_paths_for_biome(biome_name):
            layer_name = self._get_layer_name_from_transform_path(biome_name, layer_transform_path)
            self._set_biome_bifrost_surface_subtractive(biome_name, layer_name, surface_name)

    def _set_layer_surface_additive(self, biome_name, layer_name, surface_data):
        surface_path = self._get_layer_surface_path(biome_name, layer_name, surface_data["name"])
        self._set_surface_type_attribute(surface_path, "additive")
        self._disconnect_bifrost_subtractive_surface_node(biome_name, layer_name, surface_data)
        self._set_layer_bifrost_surface_additive(biome_name, layer_name, surface_data["name"])

    def _set_layer_surface_subtractive(self, biome_name, layer_name, surface_data):
        surface_path = self._get_layer_surface_path(biome_name, layer_name, surface_data["name"])
        self._set_surface_type_attribute(surface_path, "subtractive")
        self._set_layer_bifrost_surface_subtractive(biome_name, layer_name, surface_data["name"])

    def _set_biome_surface_falloff(self, biome_name, surface_name, value):
        subtract_surface_node = self._get_biome_subtractive_surface_node_name(surface_name)
        for layer_graph_path in self._get_layers_graphs_paths_for_biome(biome_name):
            bifrost_utils.set_port_value(
                layer_graph_path,
                "/" + subtract_surface_node + "/scale_falloff_on_off",
                "condition",
                self._bool_to_string(value)
            )

    def _set_biome_surface_falloff_radius(self, biome_name, surface_name, value):
        subtract_surface_node = self._get_biome_subtractive_surface_node_name(surface_name)
        for layer_graph_path in self._get_layers_graphs_paths_for_biome(biome_name):
            bifrost_utils.set_port_value(
                layer_graph_path,
                "/" + subtract_surface_node + "/falloff_radius",
                "from_end",
                value
            )

    def _set_layer_surface_falloff(self, biome_name, layer_name, surface_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        subtract_surface_node = self._get_layer_subtractive_surface_node_name(surface_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/" + subtract_surface_node + "/scale_falloff_on_off",
            "condition",
            self._bool_to_string(value)
        )

    def _set_layer_surface_falloff_radius(self, biome_name, layer_name, surface_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        subtract_surface_node = self._get_layer_subtractive_surface_node_name(surface_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/" + subtract_surface_node + "/falloff_radius",
            "from_end",
            value
        )

    def _add_asset_meshes(self, biome_name, layer_name, asset_name, meshes_paths):
        asset_node = self._get_asset_path(biome_name, layer_name, asset_name)

        for mesh_path in meshes_paths:
            message_attribute_name = self._get_next_available_message_name(asset_node)
            cmds.addAttr(
                asset_node,
                ln=message_attribute_name,
                at="message"
            )
            cmds.connectAttr("{}.message".format(mesh_path), "{}.{}".format(asset_node, message_attribute_name))
        asset_meshes = self._get_asset_meshes(biome_name, layer_name, asset_name)

        self._set_asset_meshes(biome_name, layer_name, asset_name, asset_meshes)

    def _remove_biome_surfaces(self, biome_name, surfaces_data):
        for surface_data in surfaces_data:
            self._remove_biome_surface(biome_name, surface_data)

    def _remove_biome_surface(self, biome_name, surface_data):
        surface_name = surface_data["name"]
        surface_path = self._get_biome_surface_path(biome_name, surface_name)
        cmds.delete([surface_path])
        for layer_transform_path in self._get_layers_transforms_paths_for_biome(biome_name):
            layer_name = self._get_object_name_from_path(layer_transform_path)
            self._remove_biome_surface_input_node(biome_name, layer_name, surface_name)
            self._remove_biome_surface_subtractive_node(biome_name, layer_name, surface_name)

    def _remove_layer_surfaces(self, biome_name, layer_name, surfaces_data):
        for surface_data in surfaces_data:
            self._remove_layer_surface(biome_name, layer_name, surface_data)

    def _remove_layer_surface(self, biome_name, layer_name, surface_data):
        surface_name = surface_data["name"]
        surface_path = self._get_layer_surface_path(biome_name, layer_name, surface_name)
        cmds.delete([surface_path])
        self._remove_layer_surface_input_node(biome_name, layer_name, surface_name)
        self._remove_layer_surface_subtractive_node(biome_name, layer_name, surface_name)

    def _remove_biome_surface_input_node(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surface_input_node = self._get_biome_surface_input_node_name(surface_name)
        bifrost_utils.remove_node(layer_graph_path, surface_input_node)

    def _remove_biome_surface_subtractive_node(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        subtract_surface_node = self._get_biome_subtractive_surface_node_name(surface_name)
        bifrost_utils.remove_node(layer_graph_path, subtract_surface_node)

    def _remove_layer_surface_input_node(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surface_input_node = self._get_layer_surface_input_node_name(surface_name)
        bifrost_utils.remove_node(layer_graph_path, surface_input_node)

    def _remove_layer_surface_subtractive_node(self, biome_name, layer_name, surface_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        subtract_surface_node = self._get_layer_subtractive_surface_node_name(surface_name)
        bifrost_utils.remove_node(layer_graph_path, subtract_surface_node)

    def _disconnect_bifrost_subtractive_surface_node(self, biome_name, layer_name, surface_data):
        surface_name = surface_data["name"]
        surface_parent = surface_data["parent"]
        if surface_parent == "biome":
            subtract_node_name = self._get_biome_subtractive_surface_node_name(surface_name)
        else:
            subtract_node_name = self._get_layer_subtractive_surface_node_name(surface_name)

        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        bifrost_utils.disconnect_port(layer_graph_path, subtract_node_name, "delete_indices")
        bifrost_utils.disconnect_port(layer_graph_path, subtract_node_name, "scale_values")

    def _get_layer_subtractive_surface_node_name(self, surface_name):
        return "LAYER_{}".format(self._get_subtractive_surface_node_name(surface_name))

    def _get_biome_subtractive_surface_node_name(self, surface_name):
        return "BIOME_{}".format(self._get_subtractive_surface_node_name(surface_name))

    def _get_subtractive_surface_node_name(self, surface_name):
        return "{}_subtractive_surface".format(surface_name)

    def _remove_asset_meshes(self, biome_name, layer_name, asset_name, meshes_paths):
        asset_node = self._get_asset_path(biome_name, layer_name, asset_name)
        for mesh_path in meshes_paths:
            message_attribute_name = self._get_message_attribute_from_value(asset_node, mesh_path)
            if message_attribute_name:
                cmds.deleteAttr("{}.{}".format(asset_node, message_attribute_name))
        remaining_asset_meshes = self._get_asset_meshes(biome_name, layer_name, asset_name)
        self._set_asset_meshes(biome_name, layer_name, asset_name, remaining_asset_meshes)

    def _set_biome_surfaces(
            self,
            biome_name,
            surfaces,
            surfaces_inputs_node_name,
            surfaces_array_node_name,
            surfaces_port_name
    ):
        for layer_graph_path in self._get_layers_graphs_paths_for_biome(biome_name):
            surfaces_str = " ".join(surfaces)
            try:
                bifrost_utils.remove_compound_port(layer_graph_path, surfaces_port_name)
            except RuntimeError:
                # Port does not exist (the case when the biome has no surfaces)
                pass
            if not surfaces:
                return

            bifrost_utils.add_output_port(
                layer_graph_path,
                surfaces_inputs_node_name,
                surfaces_port_name,
                default_value=surfaces_str
            )

            source_port = "{}.{}".format(
                surfaces_inputs_node_name,
                surfaces_port_name
            )
            destination_port = "{}.{}".format(
                surfaces_array_node_name,
                surfaces_port_name
            )
            bifrost_utils.connect_ports(layer_graph_path, source_port, destination_port)

    def _set_biome_additive_surfaces(self, biome_name, surfaces):
        self._set_biome_surfaces(
            biome_name,
            surfaces,
            "/" + self._get_additive_surfaces_inputs_node_name(),
            "/" + self._get_additive_surfaces_array_node_name(),
            self._get_biome_additive_surfaces_port_name()
        )

    def _set_biome_subtractive_surfaces(self, biome_name, surfaces):
        self._set_biome_surfaces(
            biome_name,
            surfaces,
            "/" + self._get_subtractive_surfaces_inputs_node_name(),
            "/" + self._get_subtractive_surfaces_array_node_name(),
            self._get_biome_subtractive_surfaces_port_name()
        )

    def _set_biome_additive_surfaces_for_layer(self, biome_name, layer_name, surfaces):
        self._set_layer_surfaces(
            biome_name,
            layer_name,
            surfaces,
            "/" + self._get_additive_surfaces_inputs_node_name(),
            "/" + self._get_additive_surfaces_array_node_name(),
            self._get_biome_additive_surfaces_port_name()
        )

    def _set_layer_surfaces(
            self,
            biome_name,
            layer_name,
            surfaces,
            surfaces_inputs_node_name,
            surfaces_array_node_name,
            surfaces_port_name
    ):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        surfaces_str = " ".join(surfaces)
        try:
            bifrost_utils.remove_compound_port(layer_graph_path, surfaces_port_name)
        except RuntimeError:
            # Port does not exist (the case when the layer has no surfaces)
            pass
        bifrost_utils.add_output_port(
            layer_graph_path,
            surfaces_inputs_node_name,
            surfaces_port_name,
            default_value=surfaces_str
        )
        if not surfaces:
            return

        source_port = "{}.{}".format(
            surfaces_inputs_node_name,
            surfaces_port_name
        )
        destination_port = "{}.{}".format(
            surfaces_array_node_name,
            surfaces_port_name
        )
        bifrost_utils.connect_ports(layer_graph_path, source_port, destination_port)

    def _set_asset_meshes(self, biome_name, layer_name, asset_name, meshes):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        asset_compound_name = self._get_asset_compound_name(asset_name)
        asset_inputs = self._get_asset_input_node_name(asset_name)
        input_value = " ".join(meshes)
        input_ports = bifrost_utils.list_ports(layer_graph_path, "/" + asset_inputs)
        if input_ports:
            try:
                bifrost_utils.remove_compound_port(layer_graph_path, input_ports[0].split(".")[-1])
            except RuntimeError:
                # Port does not exist (the case when the asset has no mesh)
                pass

        bifrost_utils.add_output_port(
            layer_graph_path,
            "/" + asset_inputs,
            self._get_input_node_suffix(),
            default_value=input_value
        )
        # Check again ports, as if the value was empty, the port not created
        ports = bifrost_utils.list_ports(layer_graph_path, "/" + asset_inputs)
        if ports:
            bifrost_utils.connect_ports(
                layer_graph_path, "/" + ports[0],
                "{}.input".format("/" + asset_compound_name), create=False
            )

    def _get_additive_surfaces_inputs_node_name(self):
        return "additive_surfaces_inputs"

    def _get_subtractive_surfaces_inputs_node_name(self):
        return "subtractive_surfaces_inputs"

    def _get_biome_additive_surfaces_port_name(self):
        return "biome_additive_surfaces"

    def _get_biome_subtractive_surfaces_port_name(self):
        return "biome_subtractive_surfaces"

    def _get_layer_additive_surfaces_port_name(self):
        return "layer_additive_surfaces"

    def _get_layer_subtractive_surfaces_port_name(self):
        return "layer_subtractive_surfaces"

    def _get_additive_surfaces_array_node_name(self):
        return "additive_surfaces_array"

    def _get_subtractive_surfaces_array_node_name(self):
        return "subtractive_surfaces_array"

    def _add_layer(self, biome_name, layer_data):
        """
        Add a layer in maya under the given biome
        :param biome_name: name of biome to add the layer to
        :param layer_name: name of layer
        """
        new_layer_path = self.get_new_layer_path()
        # Import the layer in a temp group to avoid clashing names in root scene
        temp_group = "biomes_layer_temp_group"
        temp_group_unique_path = maya_utils.make_object_path_unique("|" + temp_group)
        temp_group_unique_name = temp_group_unique_path.split("|")[-1]
        maya_utils.import_file(new_layer_path, temp_group_unique_name)
        layer_node = cmds.listRelatives(temp_group_unique_path, c=True, type="transform")[0]
        layer_name = layer_data["name"]

        layer_transform_name = self._get_layer_transform_name(biome_name, layer_name)

        cmds.rename("{}|{}".format(temp_group_unique_path, layer_node), layer_transform_name)
        cmds.parent("{}|{}".format(temp_group_unique_path, layer_transform_name), self._get_layers_group_path(biome_name))

        # Add assets group
        assets_group_path = self._get_assets_group_path(biome_name, layer_name)
        asset_group_parent = "|".join(assets_group_path.split("|")[:-1])
        asset_group_name = self._get_assets_group_name()
        cmds.group(name=asset_group_name, parent=asset_group_parent, em=True)

        # Add surfaces groups
        layer_transform_path = self._get_layer_transform_path(biome_name, layer_name)
        surfaces_group_name = self._get_surfaces_group_name()
        cmds.group(name=surfaces_group_name, parent=layer_transform_path, em=True)

        # Add and set surfaces maya nodes
        self._add_layer_surfaces_maya_nodes(biome_name, layer_name, layer_data["surfaces"])

        # Delete temp group
        cmds.delete(temp_group_unique_path)

        # Set layer data
        self._set_layer_data(biome_name, layer_data.copy())

        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_pause_graph(layer_graph_path, False)

    def _set_layer_data(self, biome_name, layer_data):
        layer_name = layer_data["name"]
        biome_data = self.model.get_biome_data(biome_name)
        self._set_layer_biome_surfaces_data(biome_name, layer_name, biome_data["surfaces"])
        self._set_layer_surfaces_data(biome_name, layer_name, layer_data["surfaces"])
        self._set_layer_assets_data(biome_name, layer_name, layer_data["assets"].copy())
        self._set_layer_scattering_data(biome_name, layer_name, layer_data["scattering"])
        self._set_layer_transforms_data(biome_name, layer_name, layer_data["transforms"])
        self._set_layer_mask_data(biome_name, layer_name, layer_data["mask"])

    def _set_layer_surfaces_data(self, biome_name, layer_name, surfaces_data):
        self._add_layer_surfaces(biome_name, layer_name, surfaces_data)

    def _set_layer_biome_surfaces_data(self, biome_name, layer_name, surfaces_data):
        self._add_biome_surfaces_for_layer(biome_name, layer_name, surfaces_data)

    def _set_layer_assets_data(self, biome_name, layer_name, assets_data):
        for asset_name, asset_data in assets_data.items():
            self._add_asset(biome_name, layer_name, asset_data)

    def _set_layer_scattering_data(self, biome_name, layer_name, scattering_data):
        self._set_scatter_mode(biome_name, layer_name, scattering_data["scatter_mode"])
        self._set_amount_mode(biome_name, layer_name, scattering_data["amount_mode"])
        self._set_amount(biome_name, layer_name, scattering_data["amount"])
        self._set_max_amount(biome_name, layer_name, scattering_data["max_amount"])
        self._set_seed(biome_name, layer_name, scattering_data["seed"])
        self._set_cull_overlapping(biome_name, layer_name, scattering_data["cull_overlapping"])
        self._set_overlapping_radius(biome_name, layer_name, scattering_data["overlapping_radius"])
        self._set_camera(biome_name, layer_name, scattering_data["camera"])

    def _set_layer_transforms_data(self, biome_name, layer_name, transforms_data):
        translate_data = transforms_data["translate"]
        rotate_data = transforms_data["rotate"]
        scale_data = transforms_data["scale"]

        self._set_layer_translate_enabled(biome_name, layer_name, translate_data["enabled"])
        self._set_layer_translate_min(biome_name, layer_name, translate_data["min"])
        self._set_layer_translate_max(biome_name, layer_name, translate_data["max"])

        self._set_layer_rotate_enabled(biome_name, layer_name, rotate_data["enabled"])
        self._set_layer_rotate_min(biome_name, layer_name, rotate_data["min"])
        self._set_layer_rotate_max(biome_name, layer_name, rotate_data["max"])

        self._set_layer_scale_enabled(biome_name, layer_name, scale_data["enabled"])
        self._set_layer_scale_min_uniform(biome_name, layer_name, scale_data["min_uniform"])
        self._set_layer_scale_max_uniform(biome_name, layer_name, scale_data["max_uniform"])

    def _set_layer_mask_data(self, biome_name, layer_name, mask_data):
        self._set_spatial_gradient(biome_name, layer_name, mask_data["spatial_gradient"])
        self._set_spatial_gradient_cull(biome_name, layer_name, mask_data["spatial_gradient_cull"])
        self._set_spatial_gradient_scale(biome_name, layer_name, mask_data["spatial_gradient_scale"])

    def _get_assets_group_path(self, biome_name, layer_name):
        layer_transform_path = self._get_layer_transform_path(biome_name, layer_name)
        return "|".join((layer_transform_path, self._get_assets_group_name()))

    def _get_biome_surfaces_group_path(self, biome_name):
        biome_transform_path = self._get_biome_transform_path(biome_name)
        return "|".join((biome_transform_path, self._get_surfaces_group_name()))

    def _get_layer_surfaces_group_path(self, biome_name, layer_name):
        layer_transform_path = self._get_layer_transform_path(biome_name, layer_name)
        return "|".join((layer_transform_path, self._get_surfaces_group_name()))

    def _get_biome_surface_path(self, biome_name, surface_name):
        biome_surfaces_group_path = self._get_biome_surfaces_group_path(biome_name)
        return "|".join((biome_surfaces_group_path, surface_name))

    def _get_layer_surface_path(self, biome_name, layer_name, surface_name):
        layer_surfaces_group_path = self._get_layer_surfaces_group_path(biome_name, layer_name)
        return "|".join((layer_surfaces_group_path, surface_name))

    def _get_assets_group_name(self):
        return "assets"

    def _get_surfaces_group_name(self):
        return "surfaces"

    def _add_asset(self, biome_name, layer_name, asset_data):
        asset_name = asset_data["name"]
        meshes = asset_data["meshes"]
        assets_group_path = self._get_assets_group_path(biome_name, layer_name)
        if not cmds.objExists(assets_group_path):
            parent = "|".join(assets_group_path.split("|")[:-1])
            group_name = self._get_assets_group_name()
            cmds.group(name=group_name, parent=parent, em=True)

        asset_node = cmds.group(name=asset_name, em=True, p=assets_group_path)
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        asset_inputs = bifrost_utils.add_input_node(
            layer_graph_path,
            name=self._get_asset_input_node_name(asset_name)
        )

        asset_compound = bifrost_utils.add_asset(
            layer_graph_path,
            self._get_asset_compound_name(asset_name)
        )
        self._add_asset_meshes(biome_name, layer_name, asset_name, meshes)
        source_port = "/{}.geometry".format(asset_compound)
        destination_port = "{}.{}".format("/create_instances.instance_geometries", "{}_geometry".format(asset_name))
        bifrost_utils.connect_ports(layer_graph_path, source_port, destination_port)

        self._connect_asset_probability(layer_graph_path, asset_name)

        self._set_asset_data(biome_name, layer_name, asset_data)

    def _set_asset_data(self, biome_name, layer_name, asset_data):
        self._set_asset_visibility(biome_name, layer_name, asset_data["name"], asset_data["visible"])
        self._set_asset_probability(biome_name, layer_name, asset_data["name"], asset_data["probability"])

    def _get_asset_probability_index(self, graph_path, asset_name):
        probability_port = "/" + self._get_asset_probability_port(graph_path, asset_name)
        node, port = probability_port.split(".")
        return cmds.vnnNode(graph_path, node, listPortChildren="instance_geometries").index(port)

    def _add_asset_more_probabilities_node(self, graph_path, asset_name):
        """
        Adds a float array and connect it to the "more_probabilities" port of
        "randomize_selection_by_probabilities" node
        :param graph_path: dag path of bifrost node
        :param asset_name: name of asset
        """
        more_probabilities_node = self._get_asset_more_probabilities_node_name(asset_name)
        bifrost_utils.add_node(
            graph_path,
            name=more_probabilities_node,
            node_type="BifrostGraph,Core::Constants,array<float>"
        )
        more_probabilities_port = "/" + bifrost_utils.list_ports(graph_path, "/" + more_probabilities_node)[-1]
        bifrost_utils.connect_port_to_compound(
            graph_path,
            more_probabilities_port,
            "/randomize_selection_by_probabilities.more_probabilities",
            create=False
        )

    def _connect_asset_probability(self, graph_path, asset_name):
        """
        Adds a probability node for the given asset
        :param graph_path: path of the bifrost graph
        :param asset_name: name of the asset
        :param float value: value of node
        :return:
        """
        asset_probability_port_path = self._get_asset_probability_port_path(asset_name)
        target_probability_index = self._get_asset_probability_index(graph_path, asset_name)
        target_probability_port = "probability_{}".format(target_probability_index)
        target_port_path = "/{}.{}".format("randomize_selection_by_probabilities", target_probability_port)
        if target_probability_index >= 8:
            # If the index is superior to 8, we are out of available ports
            # So we switch on the more_probabilities array
            if bifrost_utils.node_exists(graph_path, "more_probabilities_empty"):
                bifrost_utils.remove_node(graph_path, "more_probabilities_empty")
            bifrost_utils.add_input_port(graph_path, "/more_probabilities", target_probability_port, input_type="float")
            target_port_path = "/{}.{}".format("more_probabilities", target_probability_port)
        bifrost_utils.connect_ports(
            graph_path,
            asset_probability_port_path,
            target_port_path
        )

    def _get_output_suffix(self):
        return "output"

    def _get_compound_suffix(self):
        return "compound"

    def _get_merge_node_suffix(self):
        return "merge"

    def _get_array_suffix(self):
        return "array"

    def _get_input_node_suffix(self):
        return "input"

    def _get_probability_node_name(self):
        return "probability"

    def _get_asset_probability_port_name(self):
        return "probability"

    def _get_asset_probability_port_path(self, asset_name):
        return "/{}.{}".format(self._get_asset_compound_name(asset_name), self._get_asset_probability_port_name())

    def _get_asset_probability_value_port_path(self, asset_name):
        return "{}.value".format(self._get_asset_probability_node_path(asset_name))
    def _get_more_probabilities_node_suffix(self):
        return "more_probabilities"

    def _get_asset_more_probabilities_node_name(self, asset_name):
        return "{}_{}".format(asset_name, self._get_more_probabilities_node_suffix())

    def _get_asset_probability_node_path(self, asset_name):
        return "/{}/{}".format(self._get_asset_compound_name(asset_name), self._get_probability_node_name())

    def _get_asset_display_node_path(self, asset_name):
        return "/{}/{}".format(self._get_asset_compound_name(asset_name), self._get_asset_display_node_name())

    def _get_asset_display_node_name(self):
        return "display"

    def _get_asset_arnold_node_path(self, asset_name):
        return "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name))

    def _get_asset_input_node_name(self, asset_name):
        return "{}_{}".format(asset_name, self._get_input_node_suffix())

    def _get_asset_compound_name(self, asset_name):
        return "{}_{}".format(asset_name, self._get_compound_suffix())

    def _get_asset_merge_node_name(self, asset_name):
        return "{}_{}".format(asset_name, self._get_merge_node_suffix())

    def _get_asset_array_node_name(self, asset_name):
        return "{}_{}".format(asset_name, self._get_array_suffix())

    def _get_asset_geometry_output_name(self):
        return "geometry"

    def _remove_layer(self, biome_name, layer_name):
        """
        Removes the given layer under the given biome in maya
        :param biome_name: name of biome the layer belongs to
        :param layer_name: name of the layer to remove
        :return:
        """
        layer_path = self._get_layer_transform_path(biome_name, layer_name)
        cmds.delete(layer_path)

    def _remove_asset(self, biome_name, layer_name, asset_name):
        asset_path = self._get_asset_path(biome_name, layer_name, asset_name)
        cmds.delete(asset_path)

        # Remove related bifrost nodes
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        self._remove_bifrost_nodes_for_asset(layer_graph_path, asset_name)

    def _set_layer_visibility(self, biome_name, layer_name, visibility):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        cmds.setAttr("{}.runOnDemand".format(graph_path), not visibility)

    def _get_asset_visibility_node(self):
        return "visibility"

    # ------------------------------
    # SCATTERING
    # ------------------------------

    def _set_scatter_mode(self, biome_name, layer_name, index):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/scatter_points", "scatter_mode", index)

    def _set_amount_mode(self, biome_name, layer_name, index):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/scatter_points", "amount_mode", index)

    def _set_amount(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/scatter_points", "amount", value)

    def _set_max_amount(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/scatter_points", "max_number", int(value))

    def _set_seed(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/scatter_points", "seed", value)

    def _set_cull_overlapping(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/scatter_points", "cull_overlapping", self._bool_to_string(value))

    def _set_overlapping_radius(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/scatter_points", "overlapping_radius", value)

    def _set_viewport_display(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/viewport_display", "value", value)

    def _set_frustum_culling(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/frustum_culling_on_off", "condition", self._bool_to_string(value))

    def _set_camera(self, biome_name, layer_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        camera = None
        matching_transforms = cmds.ls(value, type="transform", l=True)
        for transform in matching_transforms:
            shape = cmds.listRelatives(transform, s=True, f=True)
            if not shape:
                continue
            if cmds.objectType(shape[0]) == "camera":
                camera = shape[0]
                break

        if not camera:
            return

        cmds.connectAttr(
            "{}.worldMatrix[0]".format(camera),
            "{}.camera_transform".format(layer_graph_path),
            force=True
            )

        cmds.connectAttr(
            "{}.verticalFilmAperture".format(camera),
            "{}.vertical_aperture".format(layer_graph_path),
            force=True
        )

        cmds.connectAttr(
            "{}.horizontalFilmAperture".format(camera),
            "{}.horizontal_aperture".format(layer_graph_path),
            force=True
        )

        cmds.connectAttr(
            "{}.focalLength".format(camera),
            "{}.focal".format(layer_graph_path),
            force=True
        )

        cmds.connectAttr(
            "{}.farClipPlane".format(camera),
            "{}.far_clip_distance".format(layer_graph_path),
            force=True
        )

        cmds.connectAttr(
            "{}.nearClipPlane".format(camera),
            "{}.near_clip_distance".format(layer_graph_path),
            force=True
        )

    def _set_frustum_offset(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/make_frustum/frustum_culling_offset", "value", value)

    def _set_frustum_display(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/frustum_display_on_off", "condition", self._bool_to_string(value))

    # ------------------------------
    # MASK
    # ------------------------------

    def _set_spatial_gradient(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(graph_path, "/spatial_gradient_on_off", "value", self._bool_to_string(value))
        self._toggle_spatial_gradient_visibility(biome_name, layer_name, value)

    def _set_spatial_gradient_cull(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/spatial_gradient/spatial_gradient_cull_on_off",
            "condition",
            self._bool_to_string(value)
        )

    def _set_spatial_gradient_scale(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/spatial_gradient/spatial_gradient_scale_on_off",
            "condition",
            self._bool_to_string(value)
        )

    def _set_noise_enabled(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise_on_off",
            "condition",
            self._bool_to_string(value)
        )

    def _set_noise_display(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise_display_on_off",
            "condition",
            self._bool_to_string(value)
        )

    def _set_magnitude(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "magnitude",
            value
        )

    def _set_num_frequencies(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "num_frequencies",
            value
        )

    def _set_frequency(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "frequency",
            value
        )

    def _set_ratio(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "ratio",
            value
        )

    def _set_frequency_ratio(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "frequency_ratio",
            value
        )

    def _set_time(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "time",
            value
        )

    def _set_time_ratio(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "time_ratio",
            value
        )

    def _set_noise_seed(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/noise/fractal_noise",
            "seed",
            value
        )

    def _toggle_spatial_gradient_visibility(self, biome_name, layer_name, visible):
        spatial_gradient_group_path = self._get_spatial_gradient_group_path(biome_name, layer_name)
        cmds.setAttr("{}.v".format(spatial_gradient_group_path), visible)

    def _get_spatial_gradient_group_path(self, biome_name, layer_name):

        spatial_gradient_group = self._get_spatial_gradient_group_name()
        layer_transform_path = self._get_layer_transform_path(biome_name, layer_name)
        return "{}|{}".format(layer_transform_path, spatial_gradient_group)

    def _get_spatial_gradient_group_name(self):
        return "spatial_gradient"

    # ------------------------------
    # ASSET SETTINGS
    # ------------------------------

    def _set_asset_visibility(self, biome_name, layer_name, asset_name, visibility):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        asset_compound = self._get_asset_compound_name(asset_name)
        asset_visibility_node = self._get_asset_visibility_node_name()
        bifrost_utils.set_port_value(
            graph_path, "/{}/{}".format(asset_compound, asset_visibility_node),
            "condition", self._bool_to_string(visibility)
        )

    def _set_asset_probability(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        probability_node = self._get_asset_probability_node_path(asset_name)
        cmds.vnnNode(layer_graph_path, probability_node, setPortDefaultValues=(
            "value", value * self._get_probability_factor()
        ))

    def _set_asset_display(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            self._get_asset_display_node_path(asset_name),
            "index",
            value
        )

    def _get_asset_visibility_node_name(self):
        return "visibility"

    # ------------------------------
    # ARNOLD
    # ------------------------------

    def _set_subdiv_type(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_type",
            value
        )

    def _set_subdiv_iterations(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_iterations",
            int(value)
        )

    def _set_subdiv_adaptive_error(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_adaptive_error",
            value
        )

    def _set_subdiv_adaptive_metric(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_adaptive_metric",
            value
        )

    def _set_subdiv_adaptive_space(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_adaptive_space",
            value
        )

    def _set_subdiv_frustum_ignore(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_frustum_ignore",
            int(value)
        )

    def _set_subdiv_uv_smoothing(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_uv_smoothing",
            value
        )

    def _set_subdiv_smooth_derivs(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "subdiv_smooth_derivs",
            int(value)
        )

    def _set_displacement_padding(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "disp_padding",
            value
        )

    def _set_displacement_height(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "disp_height",
            value
        )

    def _set_displacement_zero_value(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "disp_zero_value",
            value
        )

    def _set_displacement_autobump(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "disp_autobump",
            int(value)
        )

    def _set_displacement_visibility(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "autobump_visibility_by_ray_type",
            value
        )

    def _set_normals_smoothing(self, biome_name, layer_name, asset_name, value):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            layer_graph_path,
            "/{}/set_Arnold_mesh_settings".format(self._get_asset_compound_name(asset_name)),
            "smoothing",
            int(value)
        )

    def _get_asset_probability_port(self, graph_path, asset_name):
        asset_compound = "/" + self._get_asset_compound_name(asset_name)
        asset_compound_port = self._get_asset_geometry_output_name()
        return cmds.vnnNode(graph_path, asset_compound, listConnectedNodes=True, connectedTo=asset_compound_port)[0]

    def _get_biome_surfaces_paths(self, biome_name):
        biome_surfaces_group_path = self._get_biome_surfaces_group_path(biome_name)
        return cmds.listRelatives(biome_surfaces_group_path, c=True, f=True, type="transform")

    def _get_layer_surfaces_paths(self, biome_name, layer_name):
        layer_surfaces_group_path = self._get_layer_surfaces_group_path(biome_name, layer_name)
        return cmds.listRelatives(layer_surfaces_group_path, c=True, f=True, type="transform")

    def _get_biome_additive_surfaces(self, biome_name):
        biome_surfaces_paths = self._get_biome_surfaces_paths(biome_name)
        if not biome_surfaces_paths:
            return
        return [
            biome_surface_path for biome_surface_path in biome_surfaces_paths
            if self._get_biome_surface_type(
                biome_name,
                self._get_object_name_from_path(biome_surface_path)
            ) == "additive"
        ]

    def _get_biome_subtractive_surfaces(self, biome_name):
        biome_surfaces_paths = self._get_biome_surfaces_paths(biome_name)
        if not biome_surfaces_paths:
            return
        return [
            biome_surface_path for biome_surface_path in biome_surfaces_paths
            if self._get_biome_surface_type(
                biome_name,
                self._get_object_name_from_path(biome_surface_path)
            ) == "subtractive"
        ]

    def _get_biome_surface_type(self, biome_name, surface_name):
        biome_surface_path = self._get_biome_surface_path(biome_name, surface_name)
        return cmds.getAttr(
            "{}.{}".format(biome_surface_path, self._get_surface_type_attribute_name()),
            asString=True
        )

    def _get_layer_surface_type(self, biome_name, layer_name, surface_name):
        layer_surface_path = self._get_layer_surface_path(biome_name, layer_name, surface_name)
        return cmds.getAttr(
            "{}.{}".format(layer_surface_path, self._get_surface_type_attribute_name()),
            asString=True
        )

    def _get_surface_mesh_path(self, surface_path):
        return self._get_connected_object_from_message(surface_path, self._get_surface_mesh_path_attribute_name())

    def _get_surface_type_attribute_name(self):
        return "type"

    def _get_surface_mesh_path_attribute_name(self):
        return "path"

    def _get_layer_surfaces(self, biome_name, layer_name):
        return self._get_layer_additive_surfaces(biome_name, layer_name) + \
            self._get_layer_subtractive_surfaces(biome_name, layer_name)

    def _get_layer_additive_surfaces(self, biome_name, layer_name):
        layer_surfaces_paths = self._get_layer_surfaces_paths(biome_name, layer_name)
        if not layer_surfaces_paths:
            return
        return [
            layer_surface_path for layer_surface_path in layer_surfaces_paths
            if self._get_layer_surface_type(
                biome_name,
                layer_name,
                self._get_object_name_from_path(layer_surface_path)
            ) == "additive"
        ]

    def _get_layer_subtractive_surfaces(self, biome_name, layer_name):
        layer_surfaces_paths = self._get_layer_surfaces_paths(biome_name, layer_name)
        if not layer_surfaces_paths:
            return
        return [
            layer_surface_path for layer_surface_path in layer_surfaces_paths
            if self._get_layer_surface_type(
                biome_name,
                layer_name,
                self._get_object_name_from_path(layer_surface_path)
            ) == "subtractive"
        ]

    def _get_asset_meshes(self, biome_name, layer_name, asset_name):
        asset_path = self._get_asset_path(biome_name, layer_name, asset_name)
        return self._get_message_values_from_node(asset_path)

    def _get_message_values_from_node(self, node_path):
        values = []
        surfaces_attributes = cmds.listAttr(node_path, userDefined=True)
        if not surfaces_attributes:
            return values
        for attribute in surfaces_attributes:
            value = self._get_connected_object_from_message(node_path, attribute)
            if value:
                values.append(value)

        return values

    def _get_connected_object_from_message(self, node_path, message_attribute_name):
        connected = cmds.ls(cmds.listConnections("{}.{}".format(node_path, message_attribute_name), s=True), l=True)
        if connected:
            return connected[0]

    def _get_layers_transforms_paths_for_biome(self, biome_path):
        """
        Gets all layer's bifrost nodes for the given biome node
        :param str biome_path: maya dag path of the biome to retrieve layers nodes
        :return: list of layers nodes
        :rtype: list
        """
        return [cmds.listRelatives(obj, p=True, f=True)[0]
                for obj in self._get_layers_graphs_paths_for_biome(biome_path)]

    def _get_layers_graphs_paths_for_biome(self, biome_path):
        return [obj for obj in cmds.listRelatives(biome_path, ad=True, f=True)
                if cmds.objectType(obj) == "bifrostGraphShape"]

    def _get_biome_transform_path(self, biome_name):
        return cmds.listRelatives(self._get_biome_node_path(biome_name), p=True, f=True)[0]

    @staticmethod
    def _get_biome_node_path(biome_name):

        return cmds.ls(
            "{}_{}".format(
                biome_name,
                biomes_node.BiomesNode.TYPE_NAME),
            type=biomes_node.BiomesNode.TYPE_NAME,
            l=True)[0]

    def _get_layers_group_path(self, biome_name):
        """
        Gets the layers group path of the given biome
        The biome must exist in the scene
        :param str biome_name: name of biome
        :return: layers group dag path
        :rtype: str
        """

        return "|".join((self._get_biome_transform_path(biome_name), self._get_layers_group_name(biome_name)))

    def _get_layers_group_name(self, biome_name):
        return biome_name + self.LAYERS_GROUP_SUFFIX

    def _rename_biome(self, biome_name, new_biome_name):
        layers_group = self._get_layers_group_name(biome_name)
        biome_transform_path = self._get_biome_transform_path(biome_name)
        new_layers_group = self._get_layers_group_name(new_biome_name)
        cmds.rename(layers_group, new_layers_group)
        cmds.rename(biome_transform_path, new_biome_name)

    def _rename_asset(self, biome_name, layer_name, asset_name, new_asset_name):
        asset_path = self._get_asset_path(biome_name, layer_name, asset_name)
        cmds.rename(asset_path, new_asset_name)
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        self._rename_bifrost_nodes_for_asset(layer_graph_path, asset_name, new_asset_name)

    def _remove_bifrost_nodes_for_asset(self, graph_path, asset_name):
        asset_compound = self._get_asset_compound_name(asset_name)
        asset_probability_node = self._get_asset_probability_node_path(asset_name)
        asset_input_node = self._get_asset_input_node_name(asset_name)

        bifrost_utils.remove_nodes(graph_path, [asset_compound, asset_probability_node, asset_input_node])

    def _rename_bifrost_nodes_for_asset(self, graph_path, asset_name, new_asset_name):
        asset_compound = self._get_asset_compound_name(asset_name)
        new_asset_compound = self._get_asset_compound_name(new_asset_name)
        asset_input_node = self._get_asset_input_node_name(asset_name)
        new_asset_input_node = self._get_asset_input_node_name(new_asset_name)

        bifrost_utils.rename_node(graph_path, asset_compound, new_asset_compound)
        bifrost_utils.rename_node(graph_path, asset_input_node, new_asset_input_node)

    def _get_biomes_location(self):
        """
        Where all the biome nodes will be contained in maya
        :return: biome location dag path
        :rtype: str
        """
        return "|"

    def _get_layer_transform_path(self, biome_name, layer_name):
        return cmds.listRelatives(self._get_layer_graph_path(biome_name, layer_name), p=True, f=True)[0]

    def _get_layer_transform_name(self, biome_name, layer_name):
        return "{}_{}".format(biome_name, layer_name)

    def _get_layer_name_from_transform_path(self, biome_name, transform_path):
        transform_name = self._get_object_name_from_path(transform_path)
        if transform_name.startswith(biome_name):
            transform_name = transform_name[len(biome_name) + 1:]

        return transform_name

    def _get_layer_graph_path(self, biome_name, layer_name):
        print(biome_name, layer_name)
        biome_path = self._get_biome_transform_path(biome_name)
        for graph in self._get_layers_graphs_paths_for_biome(biome_path):
            if graph.split("|")[-1] == "{}_{}_graph".format(biome_name, layer_name):
                return graph

    def _get_layer_visibility(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return not cmds.getAttr("{}.runOnDemand".format(layer_graph_path))

    def _get_layer_scattering_data(self, biome_name, layer_name):
        scattering_data = self.model.get_default_scattering_data()

        scattering_data["scatter_mode"] = self._get_scatter_mode(biome_name, layer_name)
        scattering_data["amount_mode"] = self._get_amount_mode(biome_name, layer_name)
        scattering_data["amount"] = self._get_amount(biome_name, layer_name)
        scattering_data["max_amount"] = self._get_max_amount(biome_name, layer_name)
        scattering_data["seed"] = self._get_seed(biome_name, layer_name)
        scattering_data["cull_overlapping"] = self._get_cull_overlapping(biome_name, layer_name)
        scattering_data["overlapping_radius"] = self._get_overlapping_radius(biome_name, layer_name)
        scattering_data["viewport_display"] = self._get_viewport_display(biome_name, layer_name)
        scattering_data["frustum_culling"] = self._get_frustum_culling(biome_name, layer_name)
        scattering_data["camera"] = self._get_camera(biome_name, layer_name)
        scattering_data["frustum_offset"] = self._get_frustum_offset(biome_name, layer_name)
        scattering_data["frustum_display"] = self._get_frustum_display(biome_name, layer_name)
        return scattering_data

    def _get_asset_arnold_data(self, biome_name, layer_name, asset_name):
        arnold_data = self.model.get_default_asset_arnold_data()

        arnold_data["type"] = self._get_subdiv_type(biome_name, layer_name, asset_name)
        arnold_data["iterations"] = self._get_subdiv_iterations(biome_name, layer_name, asset_name)
        arnold_data["adaptive_error"] = self._get_subdiv_adaptive_error(biome_name, layer_name, asset_name)
        arnold_data["adaptive_metric"] = self._get_subdiv_adaptive_metric(biome_name, layer_name, asset_name)
        arnold_data["adaptive_space"] = self._get_subdiv_adaptive_space(biome_name, layer_name, asset_name)
        arnold_data["frustum_ignore"] = self._get_subdiv_frustum_ignore(biome_name, layer_name, asset_name)
        arnold_data["uv_smoothing"] = self._get_subdiv_uv_smoothing(biome_name, layer_name, asset_name)
        arnold_data["smooth_derivs"] = self._get_subdiv_smooth_derivs(biome_name, layer_name, asset_name)
        arnold_data["padding"] = self._get_displacement_padding(biome_name, layer_name, asset_name)
        arnold_data["height"] = self._get_displacement_height(biome_name, layer_name, asset_name)
        arnold_data["zero_value"] = self._get_displacement_zero_value(biome_name, layer_name, asset_name)
        arnold_data["autobump"] = self._get_displacement_autobump(biome_name, layer_name, asset_name)
        arnold_data["autobump_visibility"] = self._get_displacement_visibility(biome_name, layer_name, asset_name)
        arnold_data["smoothing"] = self._get_normals_smoothing(biome_name, layer_name, asset_name)

        return arnold_data

    def _get_layer_transforms_data(self, biome_name, layer_name):
        transforms_data = self.model.get_default_transforms_data()

        translate_data = transforms_data["translate"]
        rotate_data = transforms_data["rotate"]
        scale_data = transforms_data["scale"]

        translate_data["enabled"] = self._get_layer_translate_enabled(biome_name, layer_name)
        translate_data["min"] = self._get_layer_translate_min(biome_name, layer_name)
        translate_data["max"] = self._get_layer_translate_max(biome_name, layer_name)

        rotate_data["enabled"] = self._get_layer_rotate_enabled(biome_name, layer_name)
        rotate_data["min"] = self._get_layer_rotate_min(biome_name, layer_name)
        rotate_data["max"] = self._get_layer_rotate_max(biome_name, layer_name)

        scale_data["enabled"] = self._get_layer_scale_enabled(biome_name, layer_name)
        scale_data["uniform"] = self._get_layer_scale_uniform(biome_name, layer_name)
        scale_data["min_uniform"] = self._get_layer_scale_min_uniform(biome_name, layer_name)
        scale_data["max_uniform"] = self._get_layer_scale_max_uniform(biome_name, layer_name)
        scale_data["min"] = self._get_layer_scale_min(biome_name, layer_name)
        scale_data["max"] = self._get_layer_scale_max(biome_name, layer_name)

        transforms_data["translate"] = translate_data
        transforms_data["rotate"] = rotate_data
        transforms_data["scale"] = scale_data

        return transforms_data

    def _get_layer_mask_data(self, biome_name, layer_name):
        mask_data = self.model.get_default_mask_data()

        mask_data["spatial_gradient"] = self._get_spatial_gradient(biome_name, layer_name)
        mask_data["spatial_gradient_cull"] = self._get_spatial_gradient_cull(biome_name, layer_name)
        mask_data["spatial_gradient_scale"] = self._get_spatial_gradient_scale(biome_name, layer_name)
        mask_data["noise_enabled"] = self._get_noise_enabled(biome_name, layer_name)
        mask_data["noise_display"] = self._get_noise_display(biome_name, layer_name)
        mask_data["magnitude"] = self._get_magnitude(biome_name, layer_name)
        mask_data["num_frequencies"] = self._get_num_frequencies(biome_name, layer_name)
        mask_data["frequency"] = self._get_frequency(biome_name, layer_name)
        mask_data["ratio"] = self._get_ratio(biome_name, layer_name)
        mask_data["frequency_ratio"] = self._get_frequency_ratio(biome_name, layer_name)
        mask_data["time"] = self._get_time(biome_name, layer_name)
        mask_data["time_ratio"] = self._get_time_ratio(biome_name, layer_name)
        mask_data["noise_seed"] = self._get_noise_seed(biome_name, layer_name)

        return mask_data

    def _get_asset_path(self, biome_name, layer_name, asset_name):
        assets_group_path = self._get_assets_group_path(biome_name, layer_name)
        return "|".join((assets_group_path, asset_name))

    def _get_object_name_from_path(self, path):
        return path.split("|")[-1]

    def _get_asset_visibility(self, biome_name, layer_name, asset_name):
        """
        Get the visibility value from the scene of the given asset in the given graph
        :param str layer_node_path: dag path of bifrost graph
        :param str asset_name: name of asset
        :return: visibility value
        :rtype: bool
        """
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        asset_compound = self._get_asset_compound_name(asset_name)
        visibility_node = self._get_asset_visibility_node_name()
        visibility_value = bifrost_utils.get_port_value(layer_graph_path, "/{}/{}".format(asset_compound, visibility_node), "condition")
        return self._string_to_bool(visibility_value)

    def _get_asset_probability(self, biome_name, layer_name, asset_name):
        """
        Get the probability value from the scene of the given asset in the given graph
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param str asset_name: name of asset
        :return: probability value
        :rtype: float
        """
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return float(bifrost_utils.get_port_value(
            layer_graph_path,
            self._get_asset_probability_node_path(asset_name), "value")) / self._get_probability_factor()

    def _get_asset_display(self, biome_name, layer_name, asset_name):
        """
        Gets the display value from the scene of the given asset in the given graph
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param str asset_name: name of asset
        :return: display value
        :rtype: int
        """
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return int(bifrost_utils.get_port_value(
            layer_graph_path,
            self._get_asset_display_node_path(asset_name),
            "index"
        ))

    def _get_layer_translate_enabled(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, "/randomize_point_translation_on_off", "value"
        ))

    def _get_layer_translate_min(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(graph_path, "/randomize_point_translation", "min")

    def _get_layer_translate_max(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(graph_path, "/randomize_point_translation", "max")

    def _get_layer_rotate_enabled(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, "/randomize_point_rotation_on_off", "condition"
        ))

    def _get_layer_rotate_min(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._radians_to_degrees(
            bifrost_utils.get_port_value(graph_path, "/randomize_point_rotation", "min_radians"))

    def _get_layer_rotate_max(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._radians_to_degrees(
            bifrost_utils.get_port_value(graph_path, "/randomize_point_rotation", "max_radians"))

    def _get_layer_scale_enabled(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, "/randomize_point_scale_on_off", "condition"
        ))

    def _get_layer_scale_uniform(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, "/scale_uniform", "condition"
        ))

    def _get_layer_scale_min_uniform(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(graph_path, "/randomize_point_scale", "min")

    def _get_layer_scale_max_uniform(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(graph_path, "/randomize_point_scale", "max")

    def _get_layer_scale_min(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        x = bifrost_utils.get_port_value(graph_path, "/randomize_point_scale_x", "min")
        y = bifrost_utils.get_port_value(graph_path, "/randomize_point_scale_y", "min")
        z = bifrost_utils.get_port_value(graph_path, "/randomize_point_scale_z", "min")
        return x, y, z

    def _get_layer_scale_max(self, biome_name, layer_name):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        x = bifrost_utils.get_port_value(graph_path, "/randomize_point_scale_x", "max")
        y = bifrost_utils.get_port_value(graph_path, "/randomize_point_scale_y", "max")
        z = bifrost_utils.get_port_value(graph_path, "/randomize_point_scale_z", "max")
        return x, y, z

    def _get_spatial_gradient(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path,
            "/spatial_gradient_on_off",
            "value")
        )

    def _get_spatial_gradient_cull(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path,
            "/spatial_gradient/spatial_gradient_cull_on_off",
            "condition")
        )

    def _get_spatial_gradient_scale(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path,
            "/spatial_gradient/spatial_gradient_scale_on_off",
            "condition")
        )

    def _get_noise_enabled(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise_on_off",
            "condition")
        )

    def _get_noise_display(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise_display_on_off",
            "condition"
        ))

    def _get_magnitude(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "magnitude"
        )

    def _get_num_frequencies(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "num_frequencies"
        )

    def _get_frequency(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "frequency"
        )

    def _get_ratio(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "ratio"
        )

    def _get_frequency_ratio(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "frequency_ratio"
        )

    def _get_time(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "time"
        )

    def _get_time_ratio(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "time_ratio"
        )

    def _get_noise_seed(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(
            layer_graph_path,
            "/noise/fractal_noise",
            "seed"
        )

    def _get_scatter_mode(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return int(
            bifrost_utils.get_port_value(layer_graph_path, "/scatter_points", "scatter_mode"))

    def _get_amount_mode(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return int(
            bifrost_utils.get_port_value(layer_graph_path, "/scatter_points", "amount_mode"))

    def _get_amount(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return float(
            bifrost_utils.get_port_value(layer_graph_path, "/scatter_points", "amount"))

    def _get_max_amount(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return float(
            bifrost_utils.get_port_value(layer_graph_path, "/scatter_points", "max_number"))

    def _get_seed(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return float(
            bifrost_utils.get_port_value(layer_graph_path, "/scatter_points", "seed"))

    def _get_cull_overlapping(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return bifrost_utils.get_port_value(layer_graph_path, "/scatter_points", "cull_overlapping") == "1"

    def _get_overlapping_radius(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return float(
            bifrost_utils.get_port_value(layer_graph_path, "/scatter_points", "overlapping_radius"))

    def _get_viewport_display(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return float(
            bifrost_utils.get_port_value(layer_graph_path, "/viewport_display", "value"))

    def _get_frustum_culling(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        return self._string_to_bool(
            bifrost_utils.get_port_value(layer_graph_path, "/frustum_culling_on_off", "condition")
        )

    def _get_camera(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        connections = cmds.listConnections("{}.camera_transform".format(layer_graph_path))
        if connections:
            return connections[0]

    def _get_frustum_offset(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        return bifrost_utils.get_port_value(layer_graph_path, "/make_frustum/frustum_culling_offset", "value")

    def _get_frustum_display(self, biome_name, layer_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)

        return self._string_to_bool(
            bifrost_utils.get_port_value(layer_graph_path, "/frustum_display_on_off", "condition"))


    def _get_subdiv_type(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return int(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_type"))

    def _get_subdiv_iterations(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_iterations")

    def _get_subdiv_adaptive_error(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_adaptive_error")

    def _get_subdiv_adaptive_metric(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return int(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_adaptive_metric"))

    def _get_subdiv_adaptive_space(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return int(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_adaptive_space"))

    def _get_subdiv_frustum_ignore(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_frustum_ignore"))

    def _get_subdiv_uv_smoothing(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return int(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_uv_smoothing"))

    def _get_subdiv_smooth_derivs(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "subdiv_smooth_derivs"))

    def _get_displacement_padding(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return bifrost_utils.get_port_value(
            layer_graph_path, node_path, "disp_padding")

    def _get_displacement_height(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return bifrost_utils.get_port_value(
            layer_graph_path, node_path, "disp_height")

    def _get_displacement_zero_value(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return bifrost_utils.get_port_value(
            layer_graph_path, node_path, "disp_zero_value")

    def _get_displacement_autobump(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "disp_autobump"))

    def _get_displacement_visibility(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return bifrost_utils.get_port_value(
            layer_graph_path, node_path, "autobump_visibility_by_ray_type")

    def _get_normals_smoothing(self, biome_name, layer_name, asset_name):
        layer_graph_path = self._get_layer_graph_path(biome_name, layer_name)
        node_path = self._get_asset_arnold_node_path(asset_name)
        return self._string_to_bool(bifrost_utils.get_port_value(
            layer_graph_path, node_path, "smoothing"))

    def _set_layer_translate_enabled(self, biome_name, layer_name, enabled):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_translation_on_off",
            "value",
            self._bool_to_string(enabled)
        )

    def _set_layer_translate_min(self, biome_name, layer_name, vector):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_translation",
            "min",
            "{{{}, {}, {}}}".format(vector[0], vector[1], vector[2]))

    def _set_layer_translate_max(self, biome_name, layer_name, vector):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_translation",
            "max",
            "{{{}, {}, {}}}".format(vector[0], vector[1], vector[2])
        )

    def _set_layer_rotate_enabled(self, biome_name, layer_name, enabled):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_rotation_on_off",
            "condition",
            self._bool_to_string(enabled)
        )

    def _set_layer_rotate_min(self, biome_name, layer_name, vector):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        radians = self._degrees_to_radians(vector)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_rotation",
            "min_radians",
            "{{{}, {}, {}}}".format(
                radians[0],
                radians[1],
                radians[2],
            )
        )

    def _set_layer_rotate_max(self, biome_name, layer_name, vector):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        degrees = self._degrees_to_radians(vector)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_rotation",
            "max_radians",
            "{{{}, {}, {}}}".format(
                degrees[0],
                degrees[1],
                degrees[2],
            )
        )

    def _set_layer_scale_uniform(self, biome_name, layer_name, uniform):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/scale_uniform",
            "condition",
            self._bool_to_string(uniform)
        )

    def _set_layer_scale_enabled(self, biome_name, layer_name, enabled):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_scale_on_off",
            "condition",
            self._bool_to_string(enabled)
        )

    def _set_layer_scale_min_uniform(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_scale",
            "min",
            value
        )

    def _set_layer_scale_max_uniform(self, biome_name, layer_name, value):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        bifrost_utils.set_port_value(
            graph_path,
            "/randomize_point_scale",
            "max",
            value
        )

    def _set_layer_scale_min(self, biome_name, layer_name, vector):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        x_value = vector[0]
        y_value = vector[1]
        z_value = vector[2]

        for axis, value in zip(("x", "y", "z"), (x_value, y_value, z_value)):
            bifrost_utils.set_port_value(
                graph_path,
                "/randomize_point_scale_{}".format(axis),
                "min",
                value
            )

    def _set_layer_scale_max(self, biome_name, layer_name, vector):
        graph_path = self._get_layer_graph_path(biome_name, layer_name)
        x_value = vector[0]
        y_value = vector[1]
        z_value = vector[2]

        for axis, value in zip(("x", "y", "z"), (x_value, y_value, z_value)):
            bifrost_utils.set_port_value(
                graph_path,
                "/randomize_point_scale_{}".format(axis),
                "max",
                value
            )

    def _get_biome_surfaces_data(self, biome_name):
        """
        Gets the surfaces data of given biome
        :param str biome_name: name of biome
        :return: surfaces data
        :rtype: dict
        """
        biome_surfaces_paths = self._get_biome_surfaces_paths(biome_name)
        biome_surfaces_data = self.model.get_default_surfaces_data()
        for surface_path in biome_surfaces_paths or []:
            surface_name = self._get_object_name_from_path(surface_path)
            surface_data = self.model.get_default_biome_surface_data(surface_name)
            surface_data["path"] = self._get_surface_mesh_path(surface_path)
            surface_data["type"] = self._get_biome_surface_type(biome_name, surface_name)
            biome_surfaces_data[surface_data["name"]] = surface_data

        return biome_surfaces_data

    def _get_layer_surfaces_data(self, biome_name, layer_name):
        """
        Gets the surfaces data of given layer
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: surfaces data
        :rtype: dict
        """
        additive_surfaces = self._get_layer_additive_surfaces(biome_name, layer_name)
        subtractive_surfaces = self._get_layer_subtractive_surfaces(biome_name, layer_name)

        surfaces_data = self.model.get_default_surfaces_data()
        for additive_surface in additive_surfaces or []:
            surface_name = self._get_object_name_from_path(additive_surface)
            surface_data = self.model.get_default_layer_surface_data(surface_name)
            surface_data["type"] = "additive"
            surface_data["path"] = additive_surface
            surfaces_data[surface_name] = surface_data

        for subtractive_surface in subtractive_surfaces or []:
            surface_name = self._get_object_name_from_path(subtractive_surface)
            surface_data = self.model.get_default_layer_surface_data(surface_name)
            surface_data["type"] = "subtractive"
            surface_data["path"] = subtractive_surface
            surfaces_data[surface_name] = surface_data

        return surfaces_data

    def _get_assets_data(self, biome_name, layer_name):
        """
        Gets the assets data from the given layer
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: assets data of the layer
        :rtype: dict
        """
        assets_group_path = self._get_assets_group_path(biome_name, layer_name)
        assets_data = dict()
        for asset_name in cmds.listRelatives(assets_group_path, c=True) or []:
            asset_data = self.model.get_default_asset_data(asset_name)
            asset_data["visible"] = self._get_asset_visibility(biome_name, layer_name, asset_name)
            asset_data["probability"] = self._get_asset_probability(biome_name, layer_name, asset_name)
            asset_data["display"] = self._get_asset_display(biome_name, layer_name, asset_name)
            asset_data["meshes"] = self._get_asset_meshes(biome_name, layer_name, asset_name)
            asset_data["arnold"] = self._get_asset_arnold_data(biome_name, layer_name, asset_name)
            assets_data[asset_name] = asset_data
        return assets_data

    def _get_layer_data(self, biome_name, layer_name):
        layer_data = self.model.get_default_layer_data(layer_name)
        layer_data["assets"] = self._get_assets_data(biome_name, layer_name)
        layer_data["visible"] = self._get_layer_visibility(biome_name, layer_name)
        layer_data["scattering"] = self._get_layer_scattering_data(biome_name, layer_name)
        layer_data["transforms"] = self._get_layer_transforms_data(biome_name, layer_name)
        layer_data["mask"] = self._get_layer_mask_data(biome_name, layer_name)
        layer_data["surfaces"] = self._get_layer_surfaces_data(biome_name, layer_name)

        return layer_data

    def _get_next_available_message_name(self, node):
        """
        Gets the name of the next available message to create on a node
        :param str node: node path
        :return: message name
        :rtype: str
        """
        message = "object_{}"
        i = 1
        message_attributes = cmds.listAttr(node, userDefined=True) or []
        while message.format(i) in message_attributes:
            i += 1
        return message.format(i)

    def _get_message_attribute_from_value(self, node_path, value):
        attributes = cmds.listAttr(node_path, userDefined=True)
        if not attributes:
            return

        for attribute in attributes:
            if self._get_connected_object_from_message(node_path, attribute) == value:
                return attribute


    def _get_probability_factor(self):
        return 100

    def _string_to_bool(self, string):
        """
        Converts "1" to True and "0" to False
        :return: bool value
        :rtype: bool
        """
        return string == "1"

    def _bool_to_string(self, boolean):
        """
        Converts True to "1" and False to "0"
        :param boolean: True or False
        :return: string
        :rtype: str
        """
        if boolean:
            return "1"
        else:
            return "0"

    def _degrees_to_radians(self, degrees, decimals=2):
        """
        Converts radian to degree
        :param float or str or list[float or str] degrees: degrees to convert to degrees
        :param int decimals: number of decimals to keep
        :return: radians
        :rtype: :rtype: float or tuple[float]
        """
        degrees_list = [degrees]
        if isinstance(degrees, (list, tuple)):
            degrees_list = degrees
        radians_list = []
        for degree in degrees_list:
            radians_list.append(round(math.radians(float(degree)), decimals))
        return tuple(radians_list)

    def _radians_to_degrees(self, radians, decimals=2):
        """
        Converts degree to radian
        :param float or str or list[float or str] radians: radians to convert to degrees
        :param int decimals: number of decimals to keep
        :return: degrees
        :rtype: float or tuple[float]
        """
        radians_list = [radians]
        if isinstance(radians, (list, tuple)):
            radians_list = radians
        degrees_list = []
        for radian in radians_list:
            degrees_list.append(round(math.degrees(float(radian)), decimals))
        return tuple(degrees_list)

    def initialize_plugin(self):
        from biomes.controller.maya import bifrost_utils
        # Copy plugin and icons to maya plugins path
        app_dir_path = os.environ["MAYA_APP_DIR"]
        biomes_icon_name = "biomes.png"
        maya_version = maya_utils.get_maya_version()
        maya_version_path = "{}/{}".format(app_dir_path, maya_version)
        maya_plugins_path = "{}/plug-ins/".format(maya_version_path)
        maya_icons_path = "{}/prefs/icons".format(maya_version_path)
        biome_plugins_folder = global_utils.get_plugins_folder_path()
        maya_biomes_plugin_path = "{}/maya/biomes_node.py".format(biome_plugins_folder)
        biomes_icons_folder = global_utils.get_icons_folder_path()
        biomes_icon = "{}/{}".format(biomes_icons_folder, biomes_icon_name)
        if not os.path.exists(maya_plugins_path):
            os.mkdir(maya_plugins_path)
        global_utils.copy_file(maya_biomes_plugin_path, maya_plugins_path)
        global_utils.copy_file(biomes_icon, "{}/out_{}.png".format(maya_icons_path, biomes_node.BiomesNode.TYPE_NAME))

        # Get bifrost version
        bifrost_plugin = "bifrostGraph.py"
        maya_utils.load_plugin(bifrost_plugin)
        self.bifrost_version = bifrost_utils.get_supported_bifrost_version()
        # Copy biomes compounds and graphs to bifrost user compounds location
        user_path = global_utils.get_user_folder()
        bifrost_user_compound_path = "{}/Autodesk/Bifrost/Compounds/".format(user_path)
        biomes_compounds_folder = os.path.dirname(bifrost_files.__file__) + "/" + self.bifrost_version
        files_installed = []
        for file in os.scandir(biomes_compounds_folder):
            file_path, extension = os.path.splitext(file)
            file_name = os.path.basename(file_path)
            if not extension == ".json":
                continue
            source_path = biomes_compounds_folder + "\\" + file_name + extension
            target_path = bifrost_user_compound_path + file_name + extension
            if not os.path.exists(target_path) or not filecmp.cmp(target_path, source_path):
                global_utils.copy_file(file, bifrost_user_compound_path, file_name + extension)
                files_installed.append(file)

        if files_installed:
            if cmds.pluginInfo(bifrost_plugin, loaded=True, q=True):
                try:
                    cmds.unloadPlugin(bifrost_plugin, force=True)
                except RuntimeError:
                    return False

        maya_utils.load_plugin("biomes_node.py")

        return True


