from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pipe.constants import RESULT_PART


class FileDialogModel():
    def __init__(self):
        LOGGER.debug('FileDialogModel')
        self.scene_type = 'facial'
        self.import_mode = 'import'
        self.version = 'VALID'
        self.default_file_path = ''
        self.overriding_file_path = ''
        self.override_file_path = False
        self.auto_connect_facial = True
        self.head_controller = 'c_head_anim'
        self.replace = '_{}'.format(RESULT_PART)
        self.replace_by = ''
