from supa.lib.py_tools.features.neo_pymonk import model
from supa.lib.py_tools.features.neo_pymonk.model.character.limbs.limb \
    import limb_loc


class ModelController(object):
    """
    Holds every attribute, method and property relative to the Char
    """

    def __init__(self):
        super(ModelController, self).__init__()

    # @property
    # def selected_char_instance(self):
    #     return self.model.get_char_instance(self.selected_char_name)

    # @property
    # def selected_root_loc(self):
    #     return self.model.selected_root_loc(self.selected_char_name)

    @property
    def existing_root_locs(self):
        return model.list_root_locs()

    @property
    def root_loc(self):
        if self.existing_root_locs:
            if len(self.existing_root_locs) > 1:
                raise RuntimeError('There can be only one single root loc, '
                                   'got {}'.format(len(self.existing_root_locs)))
            return self.existing_root_locs[0]
        return None

    def get_limb_loc_from_name(self, name):
        """
        Return an existing limn_loc instance from any given name
        :param name: limb_loc name
        :type name: str, unicode
        :return: Any Limb or Root Loc with given name
        :rtype: LimbLoc, RootLoc
        """
        limb_loc.get_limb_loc_from_name(name)

    def get_limb_dict(self, limb_loc_instance):
        if not isinstance(limb_loc_instance, limb_loc.LimbLoc):
            raise TypeError('Expected instance of RootLoc or LimbLoc, '
                            'got {}'.format(type(limb_loc_instance)))
        limb_dict = {}
        limb_dict['side'] = limb_loc_instance.get_side_name()
        limb_dict['increment'] = limb_loc_instance.increment
        limb_dict['segments'] = limb_loc_instance.segments
        limb_dict['children'] = len(limb_loc_instance.get_children())
        limb_dict['global_index'] = limb_loc_instance.global_index
        return limb_dict

    def get_current_limbs_dict(self, limb_locs):
        """
        Get a list of limb_dicts from given limb_locs list
        :param limb_locs: list of limb_loc instances
        :type limb_locs: list
        :return:
        :rtype:
        """
        limbs_dict = {}
        for limb_loc in limb_locs:
            limbs_dict[limb_loc] = self.get_limb_dict(limb_loc)
        return limbs_dict
