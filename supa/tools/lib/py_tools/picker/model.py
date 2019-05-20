

class Model(object):

    SETTINGS = {
        # Graph View
        'cell_size': 1,
        'grid_step': 100,
        'grid_size': 10,
        'text_color': 'black',
        'default_color': [128, 128, 128],
        'default_prefix': 'r_,c_,l_',
        'default_suffix': '_anim',
        'simplify_rows': False,
        'simplify_columns': False,
    }

    def __init__(self):
        super(Model, self).__init__()
        self.assets = []
        self.selected_asset = None
        self.controllers = []
        self.color_dict = {}
        self.controllers_groups = []
        self.grid_instance = None
        self.prefix = self.SETTINGS.get('default_prefix')
        self.suffix = self.SETTINGS.get('default_suffix')
        self.simplify_columns = self.SETTINGS.get('simplify_columns')
        self.simplify_rows = self.SETTINGS.get('simplify_rows')
