
class LimbSelectionError(Exception):
    def __init__(self, message):
        super(LimbSelectionError, self).__init__(message)


class ConfigError(Exception):
    def __init__(self, message):
        super(ConfigError, self).__init__(message)


class LimbInstanceError(Exception):
    def __init__(self, message):
        super(LimbInstanceError, self).__init__(message)
