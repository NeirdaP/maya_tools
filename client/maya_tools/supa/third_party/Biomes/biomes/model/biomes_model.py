import random


class BiomesModel(object):
    """
    Biome Model
    Structure:
    {
    "biome_name_1":
        {
        "layers":
            {
            "layer_name_1":
                {
                "name": layer_name_1,
                "visible": True}
            "layer_name_2:
                {
                name: "layer_name_2",
                "visible": False
            }
        }
    }
    """
    DEFAULT_LAYER_NAME = "new_layer"
    DEFAULT_ASSET_NAME = "new_asset"

    def __init__(self):
        super().__init__()
        self.biomes = {}

    def add_biome(self, biome_name, biome_data=None):
        """
        :param str biome_name: name of new biome
        :param list(dict) biome_data: biome data (optional)
        """
        if not biome_data:
            biome_data = self.get_default_biome_data()
        self.biomes[biome_name] = biome_data
        return biome_data

    def add_layer(self, biome_name, layer_name, layer_data=None):
        """
        Add a layer to the given biome with the given layer name and layer data
        it makes sure the layer_name is unique compared to the other layers of its biome, and if not, renames it
        :param str biome_name: name of the biome to add the layer to
        :param str layer_name: name of the new layer
        :param dict layer_data: layer data (optional)
        :return: layer data
        :rtype: dict
        """
        if not layer_data:
            layer_data = self.get_default_layer_data(layer_name)
        layers_data = self.get_layers_data(biome_name)
        layer_unique_name = self.make_name_unique(layer_name, layers_data)
        layer_data["name"] = layer_unique_name
        if layer_data["scattering"]["seed"] == 0:
            layer_data["scattering"]["seed"] = random.randrange(0, 1000000)
        layers_data[layer_unique_name] = layer_data
        return layer_data

    def duplicate_layer(self, biome_name, layer_name):
        """
        Duplicates the given layer
        :param biome_name: name of the biome of the duplicated layer
        :param layer_name: name of the layer to duplicate
        :return: layer data
        :rtype: dict
        """
        layer_data = self.get_layer_data(biome_name, layer_name).copy()
        layer_data = self.add_layer(biome_name, layer_name, layer_data)
        return layer_data

    def duplicate_asset(self, biome_name, layer_name, asset_name):
        asset_data = self.get_asset_data(biome_name, layer_name, asset_name)
        asset_data = self.add_asset(biome_name, layer_name, asset_name, asset_data)

        return asset_data

    def add_asset(self, biome_name, layer_name, asset_name, asset_data=None):
        """
        Add an asset to the given layer from the given biome with the given asset_data
        It makes sure the asset_name is unique compared to the other assets of this layer, and if not, renames it
        :param str biome_name: name of biome's layer
        :param str layer_name: name of the layer to add the asset to
        :param dict asset_data: asset data
        :param str asset_name: name of the asset to add
        :return: asset data
        :rtype: dict
        """

        if not asset_data:
            asset_data = self.get_default_asset_data(asset_name)
        assets_data = self.get_assets_data(biome_name, layer_name)
        asset_unique_name = self.make_name_unique(asset_name, assets_data)
        asset_data["name"] = asset_unique_name
        assets_data[asset_unique_name] = asset_data

        return asset_data

    def rename_biome(self, biome_name, new_biome_name):
        """
        Removes the biome_name key and move all of its data to new_biome_name
        :param str biome_name: name of the biome to rename
        :param str new_biome_name: new name of the biome
        :return: new name
        :rtype: str
        """

        biome_data = self.get_biome_data(biome_name)
        self.remove_biome(biome_name)
        self.add_biome(new_biome_name, biome_data)

    def rename_layer(self, biome_name, layer_name, new_layer_name):
        """
        Removes the layer_name key and move all of its data to new_layer_name key under given biome name
        :param str biome_name: name of the biome the layer belongs
        :param str layer_name: name of the layer to rename
        :param str new_layer_name: new name of the layer
        :return: new layer data
        :rtype: dict
        """
        layer_data = self.get_layer_data(biome_name, layer_name)
        self.remove_layer(biome_name, layer_name)
        new_layer_data = self.add_layer(biome_name, new_layer_name, layer_data)
        return new_layer_data

    def rename_asset(self, biome_name, layer_name, asset_name, new_asset_name):
        """
        Removes the asset_name key and move all of its data to new_asset_name key for the given layer
        :param biome_name: layer's biome name
        :param layer_name: asset's layer name
        :param asset_name: name of asset to rename
        :param new_asset_name: new name for the asset
        :return: new asset data
        :rtype: dict
        """
        asset_data = self.get_asset_data(biome_name, layer_name, asset_name)
        self.remove_asset(biome_name, layer_name, asset_name)
        new_asset_data = self.add_asset(biome_name, layer_name, new_asset_name, asset_data)

        return new_asset_data

    def remove_biome(self, biome_name):
        """
        Remove biome from model
        :param str biome_name: name of biome to remove
        """
        self.biomes.pop(biome_name)

    def remove_layer(self, biome_name, layer_name):
        """
        Remove layer from model
        :param str biome_name: name of layer's biome
        :param str layer_name: name of layer to remove
        """
        layers_data = self.get_layers_data(biome_name)
        layers_data.pop(layer_name)

    def remove_asset(self, biome_name, layer_name, asset_name):
        """
        Removes asset from model
        :param biome_name: name of layer's biome
        :param layer_name: name of asset's layer
        :param asset_name: name of asset to remove
        """

        assets_data = self.get_assets_data(biome_name, layer_name)
        assets_data.pop(asset_name)

    def set_layer_visibility(self, biome_name, layer_name, visibility):
        """
        Sets visibility data to given layer in model
        :param str biome_name: layer's biome
        :param str layer_name: name of layer to set visibility
        :param bool visibility: visibility state
        """
        layer_data = self.get_layer_data(biome_name, layer_name)
        layer_data["visible"] = visibility

    def set_asset_visibility(self, biome_name, layer_name, asset_name, visibility):
        """
        Sets visibility data to given asset in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param str asset_name: name of asset to set visibility
        :param bool visibility: visibility state
        """
        asset_data = self.get_asset_data(biome_name, layer_name, asset_name)
        asset_data["visible"] = visibility

    def set_layer_translate_enabled(self, biome_name, layer_name, enabled):
        """
        Sets translate enabled data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param bool enabled: True will be enabled, False disabled
        """
        translate_data = self.get_layer_translate_data(biome_name, layer_name)
        translate_data["enabled"] = enabled

    def set_layer_translate_min(self, biome_name, layer_name, vector):
        """
        Sets translate min data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param tuple(float) vector: transform min data (x, y, z)
        """
        translate_data = self.get_layer_translate_data(biome_name, layer_name)
        translate_data["min"] = vector

    def set_layer_translate_max(self, biome_name, layer_name, vector):
        """
        Sets translate max data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param tuple(float) vector: transform max data (x, y, z)
        """
        translate_data = self.get_layer_translate_data(biome_name, layer_name)
        translate_data["max"] = vector

    def set_layer_rotate_enabled(self, biome_name, layer_name, enabled):
        """
        Sets rotate enabled data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param bool enabled: True will be enabled, False disabled
        """
        rotate_data = self.get_layer_rotate_data(biome_name, layer_name)
        rotate_data["enabled"] = enabled

    def set_layer_rotate_min(self, biome_name, layer_name, vector):
        """
        Sets rotate min data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param tuple(float) vector: rotate min data (x, y, z)
        """
        rotate_data = self.get_layer_rotate_data(biome_name, layer_name)
        rotate_data["min"] = vector

    def set_layer_rotate_max(self, biome_name, layer_name, vector):
        """
        Sets rotate max data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param tuple(float) vector: rotate max data (x, y, z)
        """
        rotate_data = self.get_layer_rotate_data(biome_name, layer_name)
        rotate_data["max"] = vector

    def set_layer_scale_enabled(self, biome_name, layer_name, enabled):
        """
        Sets scale enabled data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param bool enabled: True will be enabled, False disabled
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        scale_data["enabled"] = enabled

    def set_layer_scale_uniform(self, biome_name, layer_name, uniform):
        """
        Sets uniform data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param bool uniform: True will be uniform, False non uniform
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        scale_data["uniform"] = uniform

    def set_layer_scale_min_uniform(self, biome_name, layer_name, value):
        """
        Sets scale min data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param float value: scale min data
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        scale_data["min_uniform"] = value

    def set_layer_scale_max_uniform(self, biome_name, layer_name, value):
        """
        Sets scale max uniform data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param float value: scale max data
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        scale_data["max_uniform"] = value

    def set_layer_scale_min(self, biome_name, layer_name, vector):
        """
        Sets scale min data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param list[float] vector: scale min uniform data
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        scale_data["min"] = vector

    def set_layer_scale_max(self, biome_name, layer_name, vector):
        """
        Sets scale max data to given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :param list[float] vector: scale max uniform data
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        scale_data["max"] = vector

    def get_layer_translate_data(self, biome_name, layer_name):
        """
        Gets translate data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: translate data
        :rtype: dict
        """
        transforms_data = self.get_layer_transforms_data(biome_name, layer_name)
        return transforms_data["translate"]

    def get_layer_rotate_data(self, biome_name, layer_name):
        """
        Gets rotate data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: rotate data
        :rtype: dict
        """
        transforms_data = self.get_layer_transforms_data(biome_name, layer_name)
        return transforms_data["rotate"]

    def get_layer_scale_data(self, biome_name, layer_name):
        """
        Gets scale data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: scale data
        :rtype: dict
        """
        transforms_data = self.get_layer_transforms_data(biome_name, layer_name)
        return transforms_data["scale"]

    def get_layer_translate_enabled(self, biome_name, layer_name):
        """
        Gets translate enabled data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: enabled data
        :rtype: bool
        """
        translate_data = self.get_layer_translate_data(biome_name, layer_name)
        return translate_data["enabled"]

    def get_layer_translate_min(self, biome_name, layer_name):
        """
        Gets translate min data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: translate min data
        :rtype: tuple(float, float, float)
        """
        translate_data = self.get_layer_translate_data(biome_name, layer_name)
        return translate_data["min"]

    def get_layer_translate_max(self, biome_name, layer_name):
        """
        Gets translate min data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: translate max data
        :rtype: tuple(float, float, float)
        """
        translate_data = self.get_layer_translate_data(biome_name, layer_name)
        return translate_data["max"]

    def get_layer_rotate_enabled(self, biome_name, layer_name):
        """
        Gets rotate enabled data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: enabled data
        :rtype: bool
        """
        rotate_data = self.get_layer_rotate_data(biome_name, layer_name)
        return rotate_data["enabled"]

    def get_layer_rotate_min(self, biome_name, layer_name):
        """
        Gets rotate min data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: rotate min data
        :rtype: tuple(float, float, float)
        """
        rotate_data = self.get_layer_rotate_data(biome_name, layer_name)
        return rotate_data["min"]

    def get_layer_rotate_max(self, biome_name, layer_name):
        """
        Gets rotate max data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: rotate max data
        :rtype: tuple(float, float, float)
        """
        rotate_data = self.get_layer_rotate_data(biome_name, layer_name)
        return rotate_data["max"]

    def get_layer_scale_enabled(self, biome_name, layer_name):
        """
        Gets scale enabled data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: enabled data
        :rtype: bool
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        return scale_data["enabled"]

    def get_layer_scale_min_uniform(self, biome_name, layer_name):
        """
        Gets scale min uniform data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: scale min data
        :rtype: float
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        return scale_data["min_uniform"]

    def get_layer_scale_max_uniform(self, biome_name, layer_name):
        """
        Gets scale max uniform data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: scale max data
        :rtype: float
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        return scale_data["max_uniform"]

    def get_layer_scale_min(self, biome_name, layer_name):
        """
        Gets scale min data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: scale min data
        :rtype: list[float]
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        return scale_data["min"]

    def get_layer_scale_max(self, biome_name, layer_name):
        """
        Gets scale max data from given layer in model
        :param str biome_name: name of biome
        :param str layer_name: name of layer
        :return: scale min data
        :rtype: list[float]
        """
        scale_data = self.get_layer_scale_data(biome_name, layer_name)
        return scale_data["max"]

    def set_layers_data(self, biome_name, layers_data):
        biome_data = self.get_biome_data(biome_name)
        biome_data["layers"] = layers_data

    def set_layer_data(self, biome_name, layer_name, layer_data):
        biome_data = self.get_biome_data(biome_name)
        biome_data["layers"][layer_name] = layer_data

    def set_asset_data(self, biome_name, layer_name, asset_name, asset_data):
        assets_data = self.get_assets_data(biome_name, layer_name)
        assets_data[asset_name] = asset_data

    def set_assets_data(self, biome_name, layer_name, assets_data):
        layer_data = self.get_layer_data(biome_name, layer_name)
        layer_data["assets"] = assets_data

    def set_biome_data(self, biome_name, biome_data):
        self.biomes[biome_name] = biome_data

    def reset_biomes_data(self):
        self.biomes = {}

    def set_scatter_mode(self, biome_name, layer_name, index):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["scatter_mode"] = index

    def set_amount_mode(self, biome_name, layer_name, index):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["amount_mode"] = index

    def set_amount(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["amount"] = value

    def set_max_amount(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["max_amount"] = value

    def set_seed(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["seed"] = value

    def set_cull_overlapping(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["cull_overlapping"] = value

    def set_overlapping_radius(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["overlapping_radius"] = value

    def set_viewport_display(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["viewport_display"] = value

    def set_frustum_culling(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["frustum_culling"] = value

    def set_camera(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["camera"] = value

    def set_frustum_offset(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["frustum_offset"] = value

    def set_frustum_display(self, biome_name, layer_name, value):
        scattering_data = self.get_scattering_data(biome_name, layer_name)
        scattering_data["frustum_display"] = value

    def set_spatial_gradient(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["spatial_gradient"] = value

    def set_spatial_gradient_cull(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["spatial_gradient_cull"] = value

    def set_spatial_gradient_scale(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["spatial_gradient_scale"] = value

    def set_noise_enabled(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["noise_enabled"] = value

    def set_noise_display(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["noise_display"] = value

    def set_magnitude(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["magnitude"] = value

    def set_num_frequencies(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["num_frequencies"] = value

    def set_frequency(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["frequency"] = value

    def set_ratio(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["ratio"] = value

    def set_frequency_ratio(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["frequency_ratio"] = value

    def set_time(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["time"] = value

    def set_time_ratio(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["time_ratio"] = value

    def set_noise_seed(self, biome_name, layer_name, value):
        mask_data = self.get_mask_data(biome_name, layer_name)
        mask_data["noise_seed"] = value

    def set_asset_probability(self, biome_name, layer_name, asset_name, value):
        asset_data = self.get_asset_data(biome_name, layer_name, asset_name)
        asset_data["probability"] = value

    def set_asset_display(self, biome_name, layer_name, asset_name, value):
        asset_data = self.get_asset_data(biome_name, layer_name, asset_name)
        asset_data["display"] = value

    def set_subdiv_type(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["type"] = value

    def set_subdiv_iterations(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["iterations"] = value

    def set_subdiv_adaptive_error(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["adaptive_error"] = value

    def set_subdiv_adaptive_metric(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["adaptive_metric"] = value

    def set_subdiv_adaptive_space(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["adaptive_space"] = value

    def set_subdiv_frustum_ignore(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["frustum_ignore"] = value

    def set_subdiv_uv_smoothing(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["uv_smoothing"] = value

    def set_subdiv_smooth_derivs(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["smooth_derivs"] = value

    def set_displacement_padding(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["padding"] = value

    def set_displacement_height(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["height"] = value

    def set_displacement_zero_value(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["zero_value"] = value

    def set_displacement_autobump(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["autobump"] = value

    def set_displacement_autobump_visibility(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["autobump_visibility"] = value

    def set_normals_smoothing(self, biome_name, layer_name, asset_name, value):
        arnold_data = self.get_asset_arnold_data(biome_name, layer_name, asset_name)
        arnold_data["smoothing"] = value

    def get_scatter_mode(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["scatter_mode"]

    def get_amount_mode(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["amount_mode"]

    def get_amount(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["amount"]

    def get_max_amount(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["max_amount"]

    def get_seed(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["seed"]

    def get_cull_overlapping(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["cull_overlapping"]

    def get_overlapping_radius(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["overlapping_radius"]

    def get_viewport_display(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["viewport_display"]

    def get_frustum_culling(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["frustum_culling"]

    def get_camera(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["camera"]

    def get_frustum_offset(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["frustum_offset"]

    def get_frustum_display(self, biome_name, layer_name):
        return self.get_scattering_data(biome_name, layer_name)["frustum_display"]

    def get_spatial_gradient(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["spatial_gradient"]

    def get_spatial_gradient_cull(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["spatial_gradient_cull"]

    def get_spatial_gradient_scale(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["spatial_gradient_scale"]

    def get_noise_enabled(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["noise_enabled"]

    def get_noise_display(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["noise_display"]

    def get_magnitude(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["magnitude"]

    def get_num_frequencies(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["num_frequencies"]

    def get_frequency(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["frequency"]

    def get_ratio(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["ratio"]

    def get_frequency_ratio(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["frequency_ratio"]

    def get_time(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["time"]

    def get_time_ratio(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["time_ratio"]

    def get_noise_seed(self, biome_name, layer_name):
        return self.get_mask_data(biome_name, layer_name)["noise_seed"]

    @staticmethod
    def make_name_unique(name, data):
        """
        Checks all keys of 'data' to see if 'name' already exists, if so makes it unique
        :param str name: name to make unique
        :param dict data: data of names already contained in model
        :return: unique name
        :rtype: str
        """
        unique_name = name[:]
        i = 1
        while unique_name in data.keys():
            unique_name = name + str(i)
            i += 1

        return unique_name

    def get_biomes_data(self):
        return self.biomes

    def get_biomes_names(self):
        return self.biomes.keys()

    def get_biome_surfaces_data(self, biome_name):
        return self.get_biome_data(biome_name)["surfaces"]

    def get_biome_surface_data(self, biome_name, surface_name):
        return self.get_biome_surfaces_data(biome_name)[surface_name]

    def get_layer_surfaces_data(self, biome_name, layer_name):
        return self.get_layer_data(biome_name, layer_name)["surfaces"]

    def get_layer_surface_data(self, biome_name, layer_name, surface_name):
        return self.get_layer_surfaces_data(biome_name, layer_name)[surface_name]

    def get_biome_surface_falloff(self, biome_name, surface_name):
        return self.get_biome_surface_data(biome_name, surface_name)["falloff"]

    def get_biome_surface_falloff_radius(self, biome_name, surface_name):
        return self.get_biome_surface_data(biome_name, surface_name)["falloff_radius"]

    def get_layer_surface_falloff(self, biome_name, layer_name, surface_name):
        return self.get_layer_surface_data(biome_name, layer_name, surface_name)["falloff"]

    def get_layer_surface_falloff_radius(self, biome_name, layer_name, surface_name):
        return self.get_layer_surface_data(biome_name, layer_name, surface_name)["falloff_radius"]

    def set_biome_surface_falloff(self, biome_name, surface_name, value):
        self.get_biome_surface_data(biome_name, surface_name)["falloff"] = value

    def set_biome_surface_falloff_radius(self, biome_name, surface_name, value):
        self.get_biome_surface_data(biome_name, surface_name)["falloff_radius"] = value

    def set_layer_surface_falloff(self, biome_name, layer_name, surface_name, value):
        self.get_layer_surface_data(biome_name, layer_name, surface_name)["falloff"] = value

    def set_layer_surface_falloff_radius(self, biome_name, layer_name, surface_name, value):
        self.get_layer_surface_data(biome_name, layer_name, surface_name)["falloff_radius"] = value

    def get_asset_meshes(self, biome_name, layer_name, asset_name):
        return self.get_asset_data(biome_name, layer_name, asset_name)["meshes"]

    def get_asset_display(self, biome_name, layer_name, asset_name):
        return self.get_asset_data(biome_name, layer_name, asset_name)["display"]

    def add_biome_surface(self, biome_name, surface_name, surface_data=None):
        if not surface_data:
            surface_data = self.get_default_biome_surface_data(surface_name)

        biome_surfaces_data = self.get_biome_surfaces_data(biome_name)
        surface_unique_name = self.make_name_unique(surface_name, biome_surfaces_data)
        surface_data["name"] = surface_unique_name
        biome_surfaces_data[surface_unique_name] = surface_data

        biome_surfaces_data[surface_name] = surface_data

        return surface_data

    def add_layer_surface(self, biome_name, layer_name, surface_name, surface_data):
        if not surface_data:
            surface_data = self.get_default_layer_surface_data(surface_name)

        layer_surfaces_data = self.get_layer_surfaces_data(biome_name, layer_name)
        surface_unique_name = self.make_name_unique(surface_name, layer_surfaces_data)
        surface_data["name"] = surface_unique_name
        layer_surfaces_data[surface_unique_name] = surface_data

        return surface_data

    def set_biome_surface_additive(self, biome_name, surface_name):
        surface_data = self.get_biome_surface_data(biome_name, surface_name)
        surface_data["type"] = "additive"

    def set_biome_surface_subtractive(self, biome_name, surface_name):
        surface_data = self.get_biome_surface_data(biome_name, surface_name)
        surface_data["type"] = "subtractive"

    def set_layer_surface_additive(self, biome_name, layer_name, surface_name):
        surface_data = self.get_layer_surface_data(biome_name, layer_name, surface_name)
        surface_data["type"] = "additive"

    def set_layer_surface_subtractive(self, biome_name, layer_name, surface_name):
        surface_data = self.get_layer_surface_data(biome_name, layer_name, surface_name)
        surface_data["type"] = "subtractive"

    def add_asset_mesh(self, biome_name, layer_name, asset_name, mesh_name):
        self.get_asset_data(biome_name, layer_name, asset_name)["meshes"].append(mesh_name)

    def remove_biome_surface(self, biome_name, surface_name):
        surface_data = self.get_biome_surface_data(biome_name, surface_name).copy()
        self.get_biome_surfaces_data(biome_name).pop(surface_name)

        return surface_data

    def remove_layer_surface(self, biome_name, layer_name, surface_name):
        removed_surface_data = self.get_layer_surfaces_data(biome_name, layer_name)[surface_name].copy()
        self.get_layer_surfaces_data(biome_name, layer_name).pop(surface_name)
        return removed_surface_data

    def remove_asset_mesh(self, biome_name, layer_name, asset_name, mesh_name):
        self.get_asset_meshes(biome_name, layer_name, asset_name).remove(mesh_name)

    def get_layers_data(self, biome_name):
        if not biome_name:
            return dict()
        return self.get_biome_data(biome_name)["layers"]

    def get_assets_data(self, biome_name, layer_name):
        layer_data = self.get_layer_data(biome_name, layer_name)
        return layer_data["assets"]

    def get_asset_data(self, biome_name, layer_name, asset_name):
        return self.get_assets_data(biome_name, layer_name)[asset_name]

    def get_layer_data(self, biome_name, layer_name):
        return self.get_layers_data(biome_name)[layer_name]

    def get_scattering_data(self, biome_name, layer_name):
        return self.get_layer_data(biome_name, layer_name)["scattering"]

    def get_mask_data(self, biome_name, layer_name):
        return self.get_layer_data(biome_name, layer_name)["mask"]

    def set_scattering_data(self, biome_name, layer_name, scattering_data):
        layer_data = self.get_layer_data(biome_name, layer_name)
        layer_data["scattering"] = scattering_data

    def set_mask_data(self, biome_name, layer_name, mask_data):
        layer_data = self.get_layer_data(biome_name, layer_name)
        layer_data["mask"] = mask_data

    def get_layer_transforms_data(self, biome_name, layer_name):
        return self.get_layer_data(biome_name, layer_name)["transforms"]

    def get_asset_arnold_data(self, biome_name, layer_name, asset_name):
        return self.get_asset_data(biome_name, layer_name, asset_name)["arnold"]

    def set_asset_arnold_data(self, biome_name, layer_name, asset_name, arnold_data):
        asset_data = self.get_asset_data(biome_name, layer_name, asset_name)
        asset_data["arnold"] = arnold_data

    def set_layer_transforms_data(self, biome_name, layer_name, transforms_data):
        layer_data = self.get_layer_data(biome_name, layer_name)
        layer_data["transforms"] = transforms_data

    def set_layer_translate_data(self, biome_name, layer_name, translate_data):
        transforms_data = self.get_layer_transforms_data(biome_name, layer_name)
        transforms_data["translate"] = translate_data

    def set_layer_rotate_data(self, biome_name, layer_name, rotate_data):
        transforms_data = self.get_layer_transforms_data(biome_name, layer_name)
        transforms_data["rotate"] = rotate_data

    def set_layer_scale_data(self, biome_name, layer_name, scale_data):
        transforms_data = self.get_layer_transforms_data(biome_name, layer_name)
        transforms_data["scale"] = scale_data

    def get_biome_data(self, biome_name):
        if not biome_name:
            return self.get_default_biome_data()
        return self.biomes[biome_name]

    def get_default_biome_data(self):
        """
        Gets the default layer's data for the given layer name
        :param str name: name of the layer to initialize default data
        :return: default layer's data
        :rtype: dict
        """
        return {"layers": {}, "surfaces": {}}

    def get_default_layer_data(self, layer_name):
        return {
            "name": layer_name,
            "visible": True,
            "assets": {},
            "surfaces": self.get_default_surfaces_data(),
            "scattering": self.get_default_scattering_data(),
            "transforms": self.get_default_transforms_data(),
            "mask": self.get_default_mask_data()
        }

    def get_default_asset_data(self, asset_name):
        return {
            "visible": True,
            "display": 0,
            "name": asset_name,
            "probability": 100,
            "meshes": [],
            "arnold": self.get_default_asset_arnold_data()
        }

    def get_default_surface_data(self, surface_name):
        return {
            "parent": "biome",
            "name": surface_name,
            "type": "additive",
            "path": "",
            "falloff": True,
            "falloff_radius": 10
        }

    def get_default_biome_surface_data(self, surface_name):
        surface_data = self.get_default_surface_data(surface_name)
        surface_data["parent"] = "biome"
        return surface_data

    def get_default_layer_surface_data(self, surface_name):
        surface_data = self.get_default_surface_data(surface_name)
        surface_data["parent"] = "layer"
        return surface_data

    def get_default_scattering_data(self):
        scattering_settings = {
            "scatter_mode": 0,
            "amount_mode": 1,
            "amount": 1000,
            "max_amount": 1000000,
            "seed": 0,
            "cull_overlapping": False,
            "overlapping_radius": 0.1,
            "viewport_display": 100,
            "frustum_culling": False,
            "camera": "persp",
            "frustum_offset": 0,
            "frustum_display": False
        }
        return scattering_settings

    def get_default_transforms_data(self):
        return {
            "translate": {"enabled": False, "min": (0, 0, 0), "max": (0, 0, 0)},
            "rotate": {"enabled": False, "min": (0, 0, 0), "max": (0, 0, 0)},
            "scale": {"enabled": False, "uniform": True, "min": (1, 1, 1),
                      "max": (1, 1, 1), "min_uniform": 1, "max_uniform": 1},
        }

    def get_default_mask_data(self):
        return {
            "spatial_gradient": False,
            "spatial_gradient_cull": True,
            "spatial_gradient_scale": True,
            "noise_enabled": False,
            "noise_display": False,
            "magnitude": 1,
            "num_frequencies": 3,
            "frequency": 0.5,
            "ratio": 0.5,
            "frequency_ratio": 0.5,
            "time": 0,
            "time_ratio": 1.5,
            "noise_seed": 0
        }

    def get_default_surfaces_data(self):
        return {}

    def get_default_asset_arnold_data(self):
        return {
            "type": 1,
            "iterations": 0,
            "adaptive_error": 0,
            "adaptive_metric": 0,
            "adaptive_space": 0,
            "frustum_ignore": False,
            "uv_smoothing": 0,
            "smooth_derivs": False,
            "padding": 0,
            "height": 0,
            "zero_value": 0,
            "autobump": False,
            "autobump_visibility": False,
            "smoothing": False

        }

    def biome_exists(self, biome_name):
        """
        Checks if given biome name exists
        :param str biome_name: biome name
        :return: True or False
        :rtype: bool
        """
        return self.biomes.get(biome_name)

