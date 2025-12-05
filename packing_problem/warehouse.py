"""Classes representing free spaces, packages, containers, and warehouses."""
from __future__ import annotations

from bisect import bisect_left, insort_left
from itertools import permutations
from typing import Iterator


class Cuboid:
    """A cuboid is used to represent free space.

    The comparison methods were implemented to allow sorting of sequences of Cuboid objects such that any Cuboid
    object to the left of the current object can either be contained within or at least has smaller volume.

    It should be noted that dimension values of zero are allowed.

    Attributes:
        dimensions (tuple(float, float, float)): the length, depth, and height of the cuboid

    """

    def __init__(self, length: float, depth: float, height: float, check_volume: bool = True) -> None:
        """Create a cuboid.

        Args:
            length (float):      cuboid length
            depth (float):       cuboid depth
            height (float):      cuboid height
            check_volume (bool): If set raises a ValueError for cuboids with zero volume.

        """
        # Sanity check cuboid dimensions
        error_message = f"Invalid {self.__class__.__name__} dimensions: ({length}, {depth}, {height})"
        if length < 0 or depth < 0 or height < 0:
            raise ValueError(error_message)

        self.dimensions = (length, depth, height)

        if check_volume and self.volume == 0:
            raise ValueError(error_message)

    @property
    def length(self) -> float:
        """Return the length of the cuboid.

        Returns:
            float: cuboid length

        """
        return self.dimensions[0]

    @property
    def depth(self) -> float:
        """Return the depth of the cuboid.

        Returns:
            float: cuboid depth

        """
        return self.dimensions[1]

    @property
    def height(self) -> float:
        """Return the height of the cuboid.

        Returns:
            float: rectangular height depth

        """
        return self.dimensions[2]

    @property
    def volume(self) -> float:
        """Return the volume of the cuboid as length * depth * height.

        Returns:
            float: cuboid volume

        """
        return self.length * self.depth * self.height

    def __eq__(self, other: object) -> bool:
        """Check if self and other have congruent dimensions irrespective of rotation.

        Args:
            other (object): object to be checked against

        Returns:
            bool: True if dimensions are equal

        """
        if not isinstance(other, Cuboid):
            return NotImplemented

        return sorted(self.dimensions) == sorted(other.dimensions)

    def __lt__(self, other: object) -> bool:
        """Check if self can be contained in other (strictly less than).

        Args:
            other (object): object to be checked against

        Returns:
            bool: True if self can be contained in other

        """
        if not isinstance(other, Cuboid):
            return NotImplemented

        if self == other:
            return False

        for sd, od in zip(sorted(self.dimensions), sorted(other.dimensions)):
            if sd > od:
                return False

        return True

    def __le__(self, other: object) -> bool:
        """Check if self can be contained in other (less than or equal to).

        Args:
            other (object): object to be checked against

        Returns:
            bool: True if self can be contained in other

        """
        if not isinstance(other, Cuboid):
            return NotImplemented

        if self == other:
            return True

        return self < other

    def __str__(self) -> str:
        """Return a string representation of this object."""
        return f"Cuboid Dimensions: {self.dimensions}, Volume: {self.volume}"


class Package(Cuboid):
    """A package for adding to containers.

    Attributes:
        package_id (int):                         package ID
        container_id (int | None):                optional container ID
        orientation (tuple(float, float, float)): package dimensions after possible rotation

    """

    def __init__(
        self,
        length: float,
        depth: float,
        height: float,
        package_id: int,
        container_id: int | None = None,
    ) -> None:
        """Create a Package object.

        Args:
            length (float):            package length
            depth (float):             package depth
            height (float):            package height
            package_id (int):          package ID
            container_id (int | None): target container for package. Defaults to None.

        """
        super().__init__(length, depth, height)
        self.package_id = package_id
        self.container_id = container_id
        self.orientation = self.dimensions

    def rotations(self) -> Iterator[tuple[float, float, float]]:
        """Yield a rotation of the package.

        Permutations are sorted to reduce dependency on the initial rotation of the package and make outputs more
        predictable.

        Yields:
            rotated package dimensions

        """
        yield from sorted(permutations(self.orientation, len(self.orientation)))  # type: ignore

    def __str__(self) -> str:
        """Return a string description of this object."""
        return (
            f"Package ID: {self.package_id}, Container ID: {self.container_id}, Dimensions: {self.dimensions}, "
            f"Orientation: {self.orientation}"
        )


def heuristic_split(space: Cuboid, package: Package) -> list[Cuboid]:
    """Add package to the free space returning the splits for the remaining spaces.

    The heuristic to determine the splits is to prioritze the split that with the largest volume remaining. Any
    left-over space with a zero volume will be pruned and not returned.

    The spaces returned correspond to a space directly above the package, space in front of the package level with the
    "ground", and space to the side of the package level to the "ground".

    Args:
        space (Cuboid):    space to contain package
        package (Package): package to be added

    Raises:
        ValueError: package cannot be added to the space

    Returns:
        list[Cuboid]: new left-over spaces (min:0, max: 3) created after adding package

    """
    # Sanity check
    if not (package <= space):
        raise ValueError(f"Cannot store {package} in {space}")

    max_volume = -1.0
    spaces = []
    for orientation in package.rotations():
        # Check if the package as rotated will fit in the assigned space
        invalid_rotation = False
        for od, sd in zip(orientation, space.dimensions):
            if od > sd:
                invalid_rotation = True
                break
        if invalid_rotation:
            continue

        rotation = Cuboid(*orientation)
        candidates = [Cuboid(rotation.length, rotation.depth, space.height - rotation.height, False)]
        # Heuristically select a maximum front or side space. A more correct implementation would be to allow the two
        # spaces to overlap.
        front = Cuboid(space.length, space.depth - rotation.depth, space.height, False)
        side = Cuboid(space.length - rotation.length, space.depth, space.height, False)
        if front.volume >= side.volume:
            candidates += [front, Cuboid(space.length - rotation.length, rotation.depth, space.height, False)]
        else:
            candidates += [side, Cuboid(rotation.length, space.depth - rotation.depth, space.height, False)]

        volume = max(item.volume for item in candidates)
        if volume > max_volume:
            max_volume = volume
            spaces = candidates
            package.orientation = orientation

    # Only keep spaces with a positive volume
    return [item for item in spaces if item.volume > 0]


class Container(Cuboid):
    """A container for storing packages."""

    def __init__(self, length: float, depth: float, height: float, container_id: int) -> None:
        """Create a container for adding packages.

        Args:
            length (float):     container length
            depth (float):      container depth
            height (float):     container height
            container_id (int): container ID

        """
        super().__init__(length, depth, height)
        self.container_id = container_id
        self.free_volume = self.volume
        self.packages: dict[int, Package] = {}
        self.spaces: list[Cuboid] = [Cuboid(length, depth, height)]
        self.max_space: Cuboid = self.spaces[0]

    def add_package(self, package: Package) -> None:
        """Add a package to an available free space in the container.

        Args:
            package (Package): package to be added

        Raises:
            ValueError if package cannot be added to the container

        """
        # No available space in the container can accommodate the package
        if not (package <= self.max_space):
            raise ValueError(f"Cannot add {package} to {self}")
        elif package.package_id in self.packages:
            raise ValueError(f"Duplicate package keys for {package}")

        index = bisect_left(self.spaces, package)

        package.container_id = self.container_id
        self.packages[package.package_id] = package

        # Current cuboid will be replaced by the package and up to three new left over cuboids
        cuboid = self.spaces.pop(index)
        self.free_volume -= cuboid.volume
        new_cuboids = heuristic_split(cuboid, package)
        for item in new_cuboids:
            insort_left(self.spaces, item)
            self.free_volume += item.volume

        # Update the size of the largest maximum space still available.
        if not self.spaces:
            self.max_space = Cuboid(0, 0, 0, False)
        else:
            self.max_space = self.spaces[-1]

    def __str__(self) -> str:
        """Return a string description of this object."""
        return f"Container ID: {self.container_id}, Dimensions: {self.dimensions}, Free Volume: {self.free_volume}"


class Warehouse:
    """Tracks multiple containers and packages."""

    def __init__(self) -> None:
        """Create an empty warehouse."""
        self.containers: dict[int, Container] = {}
        self.packages: dict[int, Package] = {}

    def add_container(self, length: float, depth: float, height: float, container_id: int) -> None:
        """Create a new container and track it.

        Args:
            length (float):     container length
            depth (float):      container depth
            height (float):     container height
            container_id (int): container ID

        Raises:
            ValueError is raised if the container ID already exists

        """
        if container_id in self.containers:
            raise ValueError(f"Duplicate container ID: {container_id}")

        self.containers[container_id] = Container(length, depth, height, container_id)

    def add_package(
        self,
        length: float,
        depth: float,
        height: float,
        package_id: int,
        container_id: int | None = None,
    ) -> None:
        """Add a new package and track it.

        The package is added to the specified container if provided. Otherwise, the selected container has the smallest
        maximum space available that can accommadate the package.

        Args:
            length (float):                      package length
            depth (float):                       package depth
            height (float):                      package height
            package_id (int):                    package ID
            container_id (int | None, optional): target container for package. Defaults to None.

        Raises:
            ValueError: Raised under the following circumstances:

                - Duplicate package ID
                - Package cannot be added to specified container
                - Package cannot be added to any container if no container ID is specified

            ValueError: Invalid container ID

        """
        if package_id in self.packages:
            raise ValueError(f"Duplicate package ID: {package_id}")

        package = Package(length, depth, height, package_id, container_id)
        if container_id is not None:
            if container_id not in self.containers:
                raise ValueError(f"Invalid container ID: {container_id}")
            container = self.containers[container_id]
            # If there is no space, a ValueError will be thrown. Let caller deal with it.
            container.add_package(package)
        else:
            if not self.containers:
                raise ValueError(f"There are no containers to which {package} can be added")
            candidates = sorted((item for item in self.containers.values()), key=lambda x: x.max_space)
            max_spaces = [item.max_space for item in candidates]
            if not max_spaces or not (package <= max_spaces[-1]):
                raise ValueError(f"There is no space for {package} in any container")

            container = candidates[bisect_left(max_spaces, package)]
            container.add_package(package)

        # Only track a package if it was successfully added to a container
        self.packages[package_id] = package

    def __str__(self) -> str:
        """Return a string description of this object."""
        return f"Warehouse has {len(self.containers)} container(s) and {len(self.packages)} package(s)."
