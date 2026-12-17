ARG PYTHON_IMAGE=python:3.12.11-slim-bookworm
FROM ${PYTHON_IMAGE} AS dependencies
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg
WORKDIR /app
COPY requirements.txt requirements-dev.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

FROM dependencies AS app
ARG SOURCE_SHA=unknown
ENV SOURCE_SHA=${SOURCE_SHA}
RUN groupadd --gid 10001 ml && useradd --uid 10001 --gid ml --create-home ml \
    && mkdir /outputs && chown ml:ml /outputs
COPY src ./src
COPY configs ./configs
COPY baseline ./baseline
USER ml
CMD ["python", "-m", "src.train", "--final", "--output", "/outputs"]

FROM dependencies AS test
RUN groupadd --gid 10001 ml && useradd --uid 10001 --gid ml --create-home ml
RUN python -m pip install --no-cache-dir -r requirements-dev.txt
COPY src ./src
COPY configs ./configs
COPY baseline ./baseline
COPY tests ./tests
COPY pyproject.toml ./
USER ml
CMD ["python", "-m", "pytest", "-p", "no:cacheprovider"]

FROM app AS runtime
