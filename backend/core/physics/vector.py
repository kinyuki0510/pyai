"""2D vector class for physics calculations.

Provides immutable vector operations used throughout the physics engine.
"""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vector2D:
    """Immutable 2D vector for physics calculations.

    Attributes:
        x: Horizontal component.
        y: Vertical component.
    """

    x: float
    y: float

    def __add__(self, other: "Vector2D") -> "Vector2D":
        """Add two vectors.

        Args:
            other: The vector to add.

        Returns:
            The sum of the two vectors.
        """
        return Vector2D(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vector2D") -> "Vector2D":
        """Subtract a vector.

        Args:
            other: The vector to subtract.

        Returns:
            The difference of the two vectors.
        """
        return Vector2D(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> "Vector2D":
        """Multiply by a scalar.

        Args:
            scalar: The scalar value to multiply by.

        Returns:
            The scaled vector.
        """
        return Vector2D(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: float) -> "Vector2D":
        """Right multiply by a scalar.

        Args:
            scalar: The scalar value to multiply by.

        Returns:
            The scaled vector.
        """
        return self.__mul__(scalar)

    def __truediv__(self, scalar: float) -> "Vector2D":
        """Divide by a scalar.

        Args:
            scalar: The scalar value to divide by.

        Returns:
            The divided vector.

        Raises:
            ZeroDivisionError: If scalar is zero.
        """
        if scalar == 0:
            raise ZeroDivisionError("Cannot divide vector by zero.")
        return Vector2D(self.x / scalar, self.y / scalar)

    def __neg__(self) -> "Vector2D":
        """Negate the vector.

        Returns:
            The negated vector.
        """
        return Vector2D(-self.x, -self.y)

    def dot(self, other: "Vector2D") -> float:
        """Calculate the dot product.

        Args:
            other: The other vector.

        Returns:
            The dot product of the two vectors.
        """
        return self.x * other.x + self.y * other.y

    def magnitude(self) -> float:
        """Calculate the magnitude (length) of the vector.

        Returns:
            The Euclidean length of the vector.
        """
        return math.sqrt(self.x**2 + self.y**2)

    def normalize(self) -> "Vector2D":
        """Return a unit vector in the same direction.

        Returns:
            A unit vector, or the zero vector if magnitude is zero.
        """
        mag = self.magnitude()
        if mag == 0:
            return Vector2D(0.0, 0.0)
        return Vector2D(self.x / mag, self.y / mag)

    def distance_to(self, other: "Vector2D") -> float:
        """Calculate the distance to another point.

        Args:
            other: The target position vector.

        Returns:
            The Euclidean distance between the two points.
        """
        return (other - self).magnitude()

    @classmethod
    def zero(cls) -> "Vector2D":
        """Create a zero vector.

        Returns:
            A vector with both components set to zero.
        """
        return cls(0.0, 0.0)
