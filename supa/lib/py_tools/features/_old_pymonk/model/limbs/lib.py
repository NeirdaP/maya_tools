# import os.path


class Lib(object):
    def __init__(self, *args, **kwargs):
        super(Lib, self).__init__(*args, **kwargs)

        # hard drive location where to save .json files
        # self.

        self.LIMBS_FILE_SUFFIX = 'limbs.json'
        self.TEMPLATE_FILE_SUFFIX = 'tempalte.json'

        self.BUFFER_ITEM = 'am_buffer'
        self.GRAPH_CONFIG_ATTR = 'graph_config'
        self.HIERARCHY_CONFIG_ATTR = 'hierarchy_config'

        self.LIMB_TYPES = {}
