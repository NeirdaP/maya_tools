

class Model(object):
    '''
    Class that holds every usefulll attributes shared among different parts of
    supa anim bank user interface.
    '''

    SETTINGS = {
        # file name separator string used tu split saved data
        'filename_sep': '__',
        # None value usually at index 0 of QComboBox items
        'combo_box_none_value': '-- None --',
        # Colors
        'project_color': 'green',
        'user_color': 'green',
        'asset_color': 'blue',
        'space_color': 'yellow',
        'state_color': 'red',
        'time_color': 'yellow',
        'duration_color': 'red',
        'import_color': 'red',
        'export_color': 'green',
        'select_all_controllers_color': 'light blue',
        # Thumbnail Icon settings attributes
        'window_width': 200,
        'window_height': 200,
        # Thumbnail Icon settings attributes
        'thumbnail_width': 80,
        'thumbnail_height': 80,
        # Set to True to allow non-integer frame number in time range (450.5)
        'allow_inter_frames': True,
        # Default time mode setting
        'default_time_mode': 'Scene Range',
    }

    def __init__(self):
        super(Model, self).__init__()

        # Parameter holders ###################################################
        # Ui Selection holder attributes
        self.selected_project = None
        self.selected_user = None
        self.selected_asset = None
        self.selected_time_mode = None
        self.selected_file_name = None

        # Tab Attribute #######################################################
        self.current_tab = 0

        # Saved Data attributes ###############################################
        # QListWidgetItem <-> correpondance dictionnary
        self.saved_table_items = []
        self.saved_data_file = []
        self.selected_table_item = None
        self.selected_data_file = None

        # Filtering attributes
        self.update_saved_data_required = False
        self.filter_by_user = False
        self.filter_by_asset = False

        # import Options holders ##############################################
        self.replace_asset = None
        self.replace_id = None
        self.ignore_namespace = False
        self.on_selection_only = False
        self.at_current_frame = False

        # Saved data attributes
        # data initialization
        self.current_project = None
        self.current_user = None

        # Enter a user name here to override current_user ( bperera )
        self.current_user_override = ''

        self.registered_assets = []
        self.registered_users = []
        self.registered_admins = []

        self.anim_data = {}
        self.filtered_anim_data = {}
        self.locked_data = None

        # Ui Import attributes ################################################
        self.anim_file = None

        # Properties
        self.export_name_property = None
        self.author_property = None
        self.asset_name_property = None
        self.asset_id_property = None
        self.space_property = None
        self.min_time_property = None
        self.max_time_property = None
        self.anim_file_property = None
        self.thumbnail_property = None

        # Ui Export attributes ################################################
        self.max_time = 0.0
        self.min_time = 0.0

        self.events = {}

    def get_subscribers(self, event):
        return self.events[event]

    def register(self, event, who, callback=None):
        if not callback:
            callback = getattr(who, 'update')
        self.get_subscribers(event)[who] = callback

    def unregister(self, event, who):
        del self.get_subscribers(event)[who]

    def dispatch(self, event, message):
        for subscriber, callback in self.get_subscribers(event).iteritems():
            callback(message)
