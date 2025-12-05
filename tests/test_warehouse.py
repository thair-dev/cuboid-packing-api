"""Test classes and methods in packing_problem.warehouse.py."""

from __future__ import annotations

from math import prod
from packing_problem.warehouse import Cuboid, Package, heuristic_split, Container, Warehouse

from pytest import mark, raises


class TestCuboid:
    """Cuboid test class."""

    @mark.parametrize(
        "dimensions",
        [
            (1.0, 2.0, 3.0),
            (1.4, 2.5, 3.6),
        ],
    )
    def test_init(self, dimensions: tuple[float, float, float]):
        """Test the __init__ method."""
        cuboid = Cuboid(*dimensions)
        assert cuboid.dimensions == dimensions
        assert cuboid.length == dimensions[0]
        assert cuboid.depth == dimensions[1]
        assert cuboid.height == dimensions[2]
        assert cuboid.volume == prod(dimensions)

    def test_init_error(self) -> None:
        """Test an __init__ error."""
        with raises(ValueError, match=r"Invalid Cuboid dimensions: \(1, 2, -1\)"):
            Cuboid(1, 2, -1)

    @mark.parametrize(
        "me, other, expected",
        [
            (Cuboid(1, 2, 3), Cuboid(2, 3, 1), True),
            (Cuboid(2, 1, 2), Cuboid(1, 2, 2), True),
            (Cuboid(1, 2, 3), Cuboid(0, 0, 0, False), False),
            (Cuboid(1, 2, 3), None, False),
        ],
    )
    def test_eq(self, me: Cuboid, other: Cuboid, expected: bool) -> None:
        """Test the __eq__ method."""
        assert (me == other) is expected

    @mark.parametrize(
        "me, other, expected",
        [
            (Cuboid(1, 2, 1), Cuboid(2, 1, 1), False),
            (Cuboid(1, 1, 1), Cuboid(1, 1, 2), True),
            (Cuboid(1, 1, 2), Cuboid(1, 1, 1), False),
            (Cuboid(2, 1, 1), Cuboid(1, 2, 2), True),
            (Cuboid(1, 2, 2), Cuboid(2, 1, 1), False),
            (Cuboid(2, 3, 4), Cuboid(1, 4, 4), False),
            (Cuboid(1, 4, 4), Cuboid(2, 3, 4), False),
        ],
    )
    def test_lt(self, me: Cuboid, other: Cuboid, expected: bool) -> None:
        """Test the __lt__ method."""
        assert (me < other) is expected

    @mark.parametrize(
        "me, other, expected",
        [
            (Cuboid(1, 2, 1), Cuboid(2, 1, 1), True),
            (Cuboid(1, 1, 1), Cuboid(1, 1, 2), True),
            (Cuboid(1, 1, 2), Cuboid(1, 1, 1), False),
            (Cuboid(2, 1, 1), Cuboid(1, 2, 2), True),
            (Cuboid(1, 2, 2), Cuboid(2, 1, 1), False),
            (Cuboid(2, 3, 4), Cuboid(1, 4, 4), False),
            (Cuboid(1, 4, 4), Cuboid(2, 3, 4), False),
        ],
    )
    def test_le(self, me: Cuboid, other: Cuboid, expected: bool) -> None:
        """Test the __le__ method."""
        assert (me <= other) is expected

    def test_str(self) -> None:
        """Test the __str__ method."""
        assert str(Cuboid(1.0, 2.0, 3.0)) == "Cuboid Dimensions: (1.0, 2.0, 3.0), Volume: 6.0"


class TestPackage:
    """Package test class."""

    @mark.parametrize(
        "dimensions, package_id, container_id",
        [
            ((1.0, 2.0, 3.0), -1, None),
            ((1.4, 2.5, 3.6), 0, 1),
        ],
    )
    def test_init(self, dimensions: tuple[float, float, float], package_id: int, container_id: int | None):
        """Test the __init__ method."""
        package = Package(*dimensions, package_id, container_id)
        assert package.dimensions == package.orientation == dimensions
        assert package.length == dimensions[0]
        assert package.depth == dimensions[1]
        assert package.height == dimensions[2]
        assert package.volume == prod(dimensions)
        assert package.package_id == package_id
        assert package.container_id == container_id

    def test_rotations(self) -> None:
        """Test the rotations method."""
        package = Package(1, 2, 3, 0)
        assert sorted(package.rotations()) == [(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)]

    def test_str(self) -> None:
        """Test the __str__ method."""
        dimensions = (1.0, 2.0, 3.0)
        assert (
            str(Package(*dimensions, 0, None))
            == f"Package ID: 0, Container ID: None, Dimensions: {dimensions}, Orientation: {dimensions}"
        )
        assert (
            str(Package(*dimensions, 0, 1))
            == f"Package ID: 0, Container ID: 1, Dimensions: {dimensions}, Orientation: {dimensions}"
        )


def test_heuristic_split_empty() -> None:
    """Test the heuristic_split function with no left over spaces."""
    initial = Cuboid(2, 2, 3)
    package = Package(3, 2, 2, 0)

    assert heuristic_split(initial, package) == []
    assert package.orientation == (2, 2, 3)


def test_heuristic_split_single() -> None:
    """Test the heuristic_split function with one left over spaces."""
    initial = Cuboid(2, 2, 3)
    package = Package(3, 1, 2, 0)

    assert heuristic_split(initial, package) == [Cuboid(1, 2, 3)]
    assert package.orientation == (1, 2, 3)


def test_heuristic_split_multiple() -> None:
    """Test the heuristic_split function with three left over spaces."""
    initial = Cuboid(9, 8, 7)
    package = Package(3, 2, 1, 0)
    expected = [Cuboid(1, 2, 4), Cuboid(1, 6, 7), Cuboid(8, 8, 7)]

    split_spaces = sorted(heuristic_split(initial, package))
    assert split_spaces == expected
    assert package.orientation == (1, 2, 3)
    assert initial.volume == sum(item.volume for item in split_spaces) + package.volume
    for item in expected:
        assert item < initial

    initial = Cuboid(8, 9, 7)
    split_spaces = sorted(heuristic_split(initial, package))
    assert split_spaces == expected
    assert package.orientation == (2, 1, 3)
    assert initial.volume == sum(item.volume for item in split_spaces) + package.volume
    for item in expected:
        assert item < initial


@mark.parametrize(
    "space, package",
    [
        (Cuboid(1, 1, 1), Package(2, 1, 1, 0)),
        (Cuboid(1, 1, 1), Package(1, 1, 2, 0)),
        (Cuboid(3, 1, 1), Package(2, 2, 2, 0)),
    ],
)
def test_heuristic_split_errors(space: Cuboid, package: Package) -> None:
    """Test heuristic_split failure modes."""
    with raises(ValueError, match="Cannot store.*"):
        heuristic_split(space, package)


class TestContainer:
    """Container test classes."""

    def test_init(self) -> None:
        """Test the __init__ method."""
        container = Container(1, 2, 3, 0)
        assert container.dimensions == (1, 2, 3)
        assert container.length == 1
        assert container.depth == 2
        assert container.height == 3
        assert container.volume == container.free_volume == 6
        assert container.container_id == 0
        assert container.max_space == Cuboid(1, 2, 3)
        assert container.packages == {}
        assert container.spaces == [Cuboid(1, 2, 3)]

    def test_add_package(self) -> None:
        """Test the add_package method."""
        container = Container(9, 8, 7, 1)
        p1 = Package(3, 2, 1, 0, 5)

        container.add_package(p1)
        assert p1.orientation == (1, 2, 3)
        assert p1.container_id == 1
        assert container.spaces == [Cuboid(1, 2, 4), Cuboid(1, 6, 7), Cuboid(8, 8, 7)]
        assert container.volume == container.free_volume + p1.volume

        p2 = Package(4, 1, 2, 1, 7)
        container.add_package(p2)
        assert p2.orientation == (1, 2, 4)
        assert p2.container_id == 1
        assert container.spaces == [Cuboid(1, 6, 7), Cuboid(8, 8, 7)]
        assert container.volume == container.free_volume + p1.volume + p2.volume

    @mark.parametrize(
        "container, package",
        [
            (Container(1, 1, 1, 0), Package(2, 1, 1, 0)),
            (Container(1, 1, 1, 0), Package(1, 1, 2, 0)),
            (Container(3, 1, 1, 0), Package(2, 2, 2, 0)),
            (Container(0.25, 0.5, 0.5, 0), Package(0.5, 0.75, 0.25, 0)),
        ],
    )
    def test_add_package_errors1(self, container: Container, package: Package) -> None:
        """Test add_package method insufficient space."""
        with raises(ValueError, match="Cannot add.*"):
            container.add_package(package)

    def test_add_package_errors2(self) -> None:
        """Test add_package method with multiple adds leading to insufficient space."""
        p1 = Package(1, 1, 1, 1)
        p2 = Package(1, 1, 1, 2)

        container = Container(1.5, 1.5, 1.5, 0)
        container.add_package(p1)
        with raises(ValueError, match="Cannot add Package.*to Container.*"):
            container.add_package(p2)

    def test_add_package_duplicate(self) -> None:
        """Test add_package method duplicate package ID."""
        p1 = Package(1, 2, 3, 0)
        p2 = Package(3, 2, 1, 0)
        container = Container(10, 10, 10, 0)
        container.add_package(p1)
        with raises(ValueError, match="Duplicate package keys for.*"):
            container.add_package(p2)

    def test_str(self) -> None:
        """Test the __str__ method."""
        assert str(Container(1, 2, 3, 0)) == f"Container ID: {0}, Dimensions: (1, 2, 3), Free Volume: 6"


class TestWarehouse:
    """Warehouse test classes."""

    def test_init(self) -> None:
        """Test the __init__ method."""
        warehouse = Warehouse()
        assert warehouse.containers == warehouse.packages == {}

    def test_add_container(self) -> None:
        """Test the add_container method."""
        warehouse = Warehouse()
        warehouse.add_container(1, 2, 3, 0)
        warehouse.add_container(4, 4, 4, 1)
        assert warehouse.containers == {
            0: Container(1, 2, 3, 0),
            1: Container(4, 4, 4, 1),
        }

    def test_add_container_error(self) -> None:
        """Test an add_container failure."""
        warehouse = Warehouse()
        warehouse.add_container(1, 2, 3, 0)
        with raises(ValueError, match="Duplicate container ID: 0"):
            warehouse.add_container(4, 4, 4, 0)

    def test_add_package(self) -> None:
        """Test the add_package method."""
        warehouse = Warehouse()
        warehouse.add_container(6, 6, 4, 0)
        warehouse.add_container(2, 2, 2, 1)
        warehouse.add_container(1, 1, 1, 2)

        warehouse.add_package(2, 2, 2, 0)
        warehouse.add_package(1, 1, 1, 1, 2)
        warehouse.add_package(4, 4, 4, 2)
        warehouse.add_package(2, 2, 2, 3)

        assert warehouse.packages == {
            0: Package(2, 2, 2, 0, 2),
            1: Package(1, 1, 1, 1, 2),
            2: Package(4, 4, 4, 2, 0),
            3: Package(2, 2, 2, 3, 0),
        }

        expected_spaces = [
            Cuboid(2, 2, 2),
            Cuboid(2, 2, 4),
            Cuboid(6, 2, 4),
        ]
        warehouse0 = warehouse.containers[0]
        assert warehouse0.spaces == expected_spaces
        assert warehouse0.free_volume == sum(item.volume for item in expected_spaces)
        assert (
            warehouse0.volume == warehouse0.free_volume + Package(4, 4, 4, 2, 0).volume + Package(2, 2, 2, 3, 0).volume
        )
        assert warehouse.containers[1].free_volume == warehouse.containers[2].free_volume == 0

    def test_add_package_errors(self) -> None:
        """Test add_package failure modes."""
        warehouse = Warehouse()
        warehouse.add_container(2, 2, 2, 0)
        warehouse.add_package(2, 2, 2, 0)

        with raises(ValueError, match="Duplicate package ID: 0"):
            warehouse.add_package(1, 1, 1, 0)

        with raises(ValueError, match="There is no space for.*in any container"):
            warehouse.add_package(1, 1, 1, 1)

        with raises(ValueError, match="Invalid container ID: 5"):
            warehouse.add_package(1, 1, 1, 1, 5)

    def test_str(self) -> None:
        """Test the __str__ method."""
        warehouse = Warehouse()
        warehouse.add_container(1, 2, 3, 0)
        warehouse.add_container(4, 4, 4, 1)
        warehouse.add_package(1, 2, 4, 0)
        assert str(warehouse) == "Warehouse has 2 container(s) and 1 package(s)."
