class InvalidResponseError(Exception):
    """A response cannot be trusted as the data it claims to be; the message is shown to the user."""
