"""Create a database of free space, packages, and containers."""
from __future__ import annotations

import shutil
import sqlite3

from bisect import insort_left
from pathlib import Path

from packing_problem.warehouse import Container, Cuboid, Package, Warehouse


def initialize_database(path: Path | str) -> None:
    """Create an sqlite3 database at path.

    The database is also populated with tables for tracking free space, packages, and containers.

    Args:
        path (Path): database file path

    """
    con = sqlite3.connect(Path(path))
    with con:
        con.executescript(
            """
            create table containers(
                length DOUBLE NOT NULL,
                depth DOUBLE NOT NULL,
                height DOUBLE NOT NULL,
                container_id INTEGER NOT NULL,
                PRIMARY KEY (container_id)
            );

            create table packages(
                length DOUBLE NOT NULL,
                depth DOUBLE NOT NULL,
                height DOUBLE NOT NULL,
                package_id INTEGER NOT NULL,
                container_id INTEGER NOT NULL,
                rotated_length DOUBLE NOT NULL,
                rotated_depth DOUBLE NOT NULL,
                rotated_height DOUBLE NOT NULL,
                PRIMARY KEY (package_id),
                FOREIGN KEY (container_id) REFERENCES containers (container_id)
            );

            create table free_spaces(
                container_id INTEGER NOT NULL,
                length DOUBLE NOT NULL,
                depth DOUBLE NOT NULL,
                height DOUBLE NOT NULL,
                FOREIGN KEY (container_id) REFERENCES containers (container_id)
            );
        """
        )


def save_warehouse(path: Path | str, warehouse: Warehouse) -> None:
    """Export the warehouse into a database.

    If path already exists, it is renamed first so as to keep a backup.

    Args:
        path (Path): database file path
        warehouse (Warehouse): warehouse to export as a database

    """
    path = Path(path)
    if path.exists():
        shutil.move(path, path.with_suffix(".bak"))

    initialize_database(path)
    con = sqlite3.connect(path)

    with con:
        for container in warehouse.containers.values():
            c_row = (container.length, container.depth, container.height, container.container_id)
            con.execute(f"insert into containers values {c_row}")
            for space in container.spaces:
                s_row = (space.length, space.depth, space.height, container.container_id)
                con.execute(f"insert into free_spaces values {s_row}")

        for package in warehouse.packages.values():
            p_row = (
                package.length,
                package.depth,
                package.height,
                package.package_id,
                package.container_id,
                package.orientation[0],
                package.orientation[1],
                package.orientation[2],
            )
            con.execute(f"insert into packages values {p_row}")


def load_warehouse(path: Path | str) -> Warehouse:
    """Read the database at path and import it into a Warehouse.

    Args:
        path (Path): database file path

    Returns:
        Warehouse: populated warehouse

    """
    warehouse = Warehouse()

    con = sqlite3.connect(path)
    cur = con.cursor()
    con.row_factory = sqlite3.Row

    # Retrive all containers
    cur.execute("select * from containers")
    for row in cur.fetchall():
        items = list(row)
        container = Container(*items)
        warehouse.containers[container.container_id] = container

    # Retrieve all packages and add them to their containers
    cur.execute("select * from packages")
    for row in cur.fetchall():
        items = list(row)
        package = Package(*items[:5])
        package.orientation = tuple(items[5:])  # type: ignore
        warehouse.packages[package.package_id] = package

        # make mypy happy
        if package.container_id is None:
            raise ValueError(f"Package ID not set for {package}")
        container = warehouse.containers[package.container_id]
        container.packages[package.package_id] = package

    # Correct the containers by retrieving all of the free space
    cur.execute("select * from free_spaces")
    for row in cur.fetchall():
        items = list(row)
        space = Cuboid(*items[:-1])
        insort_left(warehouse.containers[items[-1]].spaces, space)

    for container in warehouse.containers.values():
        container.free_volume = sum(space.volume for space in container.spaces)

    con.close()

    return warehouse
