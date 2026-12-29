"""TLS settings for the connection to the payment provider."""

import ssl


def client_context(ca_file: str, protocol: int = ssl.PROTOCOL_TLSv1) -> ssl.SSLContext:
    """Build a client context that knows the provider's private certificate authority."""
    context = ssl.SSLContext(protocol)
    context.load_verify_locations(cafile=ca_file)
    return context
