"""Implemented warehouse controller."""
import packing_problem

from packing_problem.database import save_warehouse

from swagger_server.models.container import Container  # noqa: E501
from swagger_server.models.containers import Containers  # noqa: E501
from swagger_server.models.package import Package  # noqa: E501
from swagger_server import util


def container_get(container_id):  # noqa: E501
    """Get a container by ID

     # noqa: E501

    :param container_id: The ID of the container to retrieved
    :type container_id: int

    :rtype: Container
    """
    try:
        container = packing_problem.WAREHOUSE.containers[container_id]
    except KeyError:
        return f"Invalid container ID: {container_id}", 404

    response = {
        "container_id": container.container_id,
        "depth": container.depth,
        "height": container.height,
        "length": container.length,
    }
    packages = []
    for package in container.packages.values():
        packages.append(
            {
                "container_id": package.container_id,
                "depth": package.depth,
                "height": package.height,
                "length": package.length,
                "package_id": package.package_id,
            }
        )
    response["packages"] = packages
    return response, 200


def container_post(container_id, length, depth, height):  # noqa: E501
    """Add a new container

     # noqa: E501

    :param container_id: The ID of the container to create
    :type container_id: int
    :param length: The container length
    :type length: float
    :param depth: The container depth
    :type depth: float
    :param height: The container height
    :type height: float

    :rtype: None
    """
    try:
        packing_problem.WAREHOUSE.add_container(length, depth, height, container_id)
    except ValueError as e:
        return str(e), 403

    return f"{packing_problem.WAREHOUSE.containers[container_id]}", 201


def containers_get():  # noqa: E501
    """Retrieve all containers in the warehouse

     # noqa: E501

    :rtype: Containers
    """
    # Return back to the user an error response as there is no containers in the warehouse
    if not packing_problem.WAREHOUSE.containers:
        return "Error: no containers in the warehouse", 404

    response = []
    for container in packing_problem.WAREHOUSE.containers.values():
        response.append(
            {
                "container_id": container.container_id,
                "depth": container.depth,
                "height": container.height,
                "length": container.length,
            }
        )
    return response, 200


def export_get():  # noqa: E501
    """Export or write current state of warehouse to disk

     # noqa: E501

    :rtype: None
    """
    save_warehouse(packing_problem.DATABASE_FILE, packing_problem.WAREHOUSE)
    return f"Warehouse exported to {packing_problem.DATABASE_FILE}", 200


def package_get(package_id):  # noqa: E501
    """Get a package by ID

     # noqa: E501

    :param package_id: The ID of the package to retrieved
    :type package_id: int

    :rtype: Package
    """
    try:
        package = packing_problem.WAREHOUSE.packages[package_id]
    except KeyError:
        return f"Invalid package ID: {package_id}", 404

    response = {
        "container_id": package.container_id,
        "depth": package.depth,
        "height": package.height,
        "length": package.length,
        "package_id": package.package_id,
    }
    return response, 200


def package_post(package_id, length, depth, height, container_id=None):  # noqa: E501
    """Add a new package

     # noqa: E501

    :param package_id: The ID of the package to create
    :type package_id: int
    :param length: The package length
    :type length: float
    :param depth: The package depth
    :type depth: float
    :param height: The package height
    :type height: float
    :param container_id: The desired container to add package to
    :type container_id: int

    :rtype: None
    """
    try:
        packing_problem.WAREHOUSE.add_package(length, depth, height, package_id, container_id)
    except ValueError as e:
        return str(e), 403
    return f"{packing_problem.WAREHOUSE.packages[package_id]}", 201
