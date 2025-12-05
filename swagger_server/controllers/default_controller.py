"""Implemented default controller."""
import yaml


def specification_get():  # noqa: E501
    """Return application OAS specification

     # noqa: E501


    :rtype: object
    """
    with open("openapi/specification.yaml") as spec:
        return yaml.safe_load(spec), 200
