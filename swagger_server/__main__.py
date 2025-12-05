"""Template code generated Swagger app with minor changes."""
import connexion

# Importing here so that the warehouse is loaded from file
import packing_problem

from swagger_server import encoder


def main():
    app = connexion.App(__name__, specification_dir="./swagger/")
    app.app.json_encoder = encoder.JSONEncoder
    app.add_api("swagger.yaml", arguments={"title": "Cuboid Packing Problem"}, pythonic_params=True)
    app.run(port=8080)


if __name__ == "__main__":
    main()
