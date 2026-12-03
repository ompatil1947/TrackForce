"""Custom exceptions for configuration loading and validation."""


class ConfigError(Exception):
    """Raised when reading or parsing a configuration file fails."""


class ValidationError(ValueError):
    """Raised when a configuration record violates a schema rule."""

    def __init__(self, field: str, message: str) -> None:
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")
