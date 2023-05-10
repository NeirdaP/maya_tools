class NoControllerError(Exception):
    def __init__(self, message):
        super(NoControllerError, self).__init__(message)
