"""TLS settings for the connection to the payment provider."""

import ssl


def client_context(ca_file: str) -> ssl.SSLContext:
    """Build a client context that knows the provider's private certificate authority."""
    return ssl.create_default_context(cafile=ca_file)
