"""Custom application exceptions.

Defines domain-specific exceptions used throughout the application.
These are caught by the global error handler and converted to HTTP responses.
"""


class AppError(Exception):
    """Base class for all application errors."""

    pass


class NotFoundError(AppError):
    """Raised when a requested resource does not exist.

    Args:
        resource: The resource type (e.g. "Simulation", "Particle").
        id: The ID that was not found.
    """

    def __init__(self, resource: str, id: object) -> None:
        super().__init__(f"{resource} with id '{id}' not found.")
        self.resource = resource
        self.id = id


class ValidationError(AppError):
    """Raised when input data fails business rule validation.

    Args:
        message: Description of the validation failure.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message)


class SimulationError(AppError):
    """Raised when a simulation operation cannot be performed.

    Args:
        message: Description of the error.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message)


class MaxParticlesExceededError(SimulationError):
    """Raised when attempting to add more particles than the configured limit.

    Args:
        current: Current particle count.
        maximum: Maximum allowed particles.
    """

    def __init__(self, current: int, maximum: int) -> None:
        super().__init__(
            f"Cannot add particle: simulation has {current} particles "
            f"(maximum is {maximum})."
        )
        self.current = current
        self.maximum = maximum
