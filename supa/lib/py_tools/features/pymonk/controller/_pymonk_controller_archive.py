

class PymonkControllerArchive():
    def display_last_limb_info(self):
        """
        Update view info labels with last selected limb's information.
        """
        LOGGER.info('self.selected_limbs: {}'.format(self.selected_limbs))
        if not self.selected_limbs:
            LOGGER.info('Nothing selected')

        last_selected_limb = self.selected_limbs[-1]
        LOGGER.info('last_selected_limb: {}'.format(last_selected_limb))

        last_limb_dict = limbs_dict.get(last_limb)

        if last_limb:
            LOGGER.info("Querying last_limb '{}' color and name...".format(
                last_limb))
            color = self.get_limb_color(last_limb)
            limb_name = self.get_limb_name(last_limb)

        self.view.update_selected_node_parent_btn(limb_parent_name)
        self.view.update_last_selected_btn(limb_name, color)
        self.view.update_limb_attributes(last_limb_dict)
