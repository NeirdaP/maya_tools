from .model_bank iport limbs
print 'automonk.model module.'


class Model(object):
    def __init__(self):
        super(Model, self).__init__()
        self.chars = []
        self.chars_instances = {}

    def get_limb_types(self):
        return limbs.get_limb_types()

    def check_limb_type(self, limb_instance):
        logging.debug("Checking limb_instance '{}' ...".format(limb_instance))
        # logging.debug(
        #     "self.get_limb_types(): '{}' ...".format(self.get_limb_types()))
        # if limb_type in self.get_limb_types():
        #     logging.debug("limb_type '{}' is valid.".format(limb_type))
        #     return True
        # return False
        return issubclass(type(limb_instance), limb.Limb)

    def set_limb_type(self, _type):
        """
        Set Limb segments Value
        """
        pass

    def add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        self.controller.add_limb(self.get_new_limb_type())

    def parent_limbs(self):
        """Parent every selected limb as children of the last selected limb."""
        selected_limbs = self.controller.get_selected_limb_instances()
        if len(selected_limbs) < 2:
            raise exceptions.LimbSelectionError(
                'Please Select at least two limbs to reparent.')
        self.controller.parent_limb(
            child_limbs=selected_limbs[:-1], parent_limb=selected_limbs[-1])

    def print_char_dict(self):
        """Print Character's config Dict"""
        self.draw_char()
