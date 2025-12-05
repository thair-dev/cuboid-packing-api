# coding: utf-8

from __future__ import absolute_import

from flask import json
from six import BytesIO

from swagger_server.models.container import Container  # noqa: E501
from swagger_server.models.containers import Containers  # noqa: E501
from swagger_server.models.package import Package  # noqa: E501
from swagger_server.test import BaseTestCase


class TestWarehouseController(BaseTestCase):
    """WarehouseController integration test stubs"""

    def test_container_get(self):
        """Test case for container_get

        Get a container by ID
        """
        query_string = [("container_id", 56)]
        response = self.client.open("/container", method="GET", query_string=query_string)
        self.assert200(response, "Response body is : " + response.data.decode("utf-8"))

    def test_container_post(self):
        """Test case for container_post

        Add a new container
        """
        query_string = [("container_id", 56), ("length", 1.2), ("depth", 1.2), ("height", 1.2)]
        response = self.client.open("/container", method="POST", query_string=query_string)
        self.assert200(response, "Response body is : " + response.data.decode("utf-8"))

    def test_containers_get(self):
        """Test case for containers_get

        Retrieve all containers in the warehouse
        """
        response = self.client.open("/containers", method="GET")
        self.assert200(response, "Response body is : " + response.data.decode("utf-8"))

    def test_export_get(self):
        """Test case for export_get

        Export or write current state of warehouse to disk
        """
        response = self.client.open("/export", method="GET")
        self.assert200(response, "Response body is : " + response.data.decode("utf-8"))

    def test_package_get(self):
        """Test case for package_get

        Get a package by ID
        """
        query_string = [("package_id", 56)]
        response = self.client.open("/package", method="GET", query_string=query_string)
        self.assert200(response, "Response body is : " + response.data.decode("utf-8"))

    def test_package_post(self):
        """Test case for package_post

        Add a new package
        """
        query_string = [("package_id", 56), ("length", 1.2), ("depth", 1.2), ("height", 1.2), ("container_id", 56)]
        response = self.client.open("/package", method="POST", query_string=query_string)
        self.assert200(response, "Response body is : " + response.data.decode("utf-8"))


if __name__ == "__main__":
    import unittest

    unittest.main()
