# Image can be built as follows:
# docker build --rm -t packing_problem:latest .
FROM python:3.9.10-bullseye

# Server will be run inside the container on port 8080
EXPOSE 8080

# Copy the build context containing the package to be deployed to the image
WORKDIR /opt/packing_problem
COPY ./ ./

# Install poetry and package. Also bootstrap database.
RUN pip install poetry && \
	poetry config virtualenvs.create false && \
	poetry install

# By default launch the server using the entry point installed by poetry
CMD ["run_server"]
