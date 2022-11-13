class UserCancelledError(BaseException):
    message = 'Cancelled by user.'

    def __init__(self, *args, **kwargs):
        super(UserCancelledError, self).__init__(self.message, *args, **kwargs)
