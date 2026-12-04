"""Errors the domain can raise.

Everything derives from `DomainError`, so outer layers can catch the whole
family in one place (see `skillpath.web.errors`) without knowing each member.
"""


class DomainError(Exception):
    """Base class for every rule violation or failed lookup in the domain."""
