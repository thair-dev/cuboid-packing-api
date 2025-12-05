# Backend Engineering Technical Challenge — Problem Statement

This document describes the requirements for a backend engineering technical exercise. The goal is to design and implement a small API service that manages “containers” and “packages,” enforces dimensional constraints, and exposes a specification describing the API.

## Requirements

1. Implement the application in Python or Java. Use of Docker is optional.

2. Provide an endpoint for creating a container, defined by:
   - id
   - height
   - length
   - depth

3. Provide an endpoint for creating a package, defined by:
   - id
   - height
   - length
   - depth
   - optional container_id

   Behavior:
   - If a container_id is provided, the package must fit; otherwise return an informative error.
   - If no container_id is provided, the package should be placed into any container with enough remaining space.
   - If no container can accommodate the package, return an informative error.

4. Provide an endpoint for listing all containers.

5. Provide endpoints for retrieving:
   - a container by ID (including its packages),
   - a package by ID (including its container_id).

6. Provide an endpoint that returns an OpenAPI specification (UI optional).

7. Container and package IDs are provided by the client; they are not auto-generated.

8. All measurements share a common unit.

9. Support placing multiple packages into a container.

10. Algorithmic optimality is not required. Reasonable utilization is acceptable.
    - Reordering packages is not allowed.
    - Rotation may be supported (optional bonus).

11. Any database type may be used (embedded or Dockerized).

12. Provide concise build/install/run instructions in the README.
