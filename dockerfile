FROM python:3.12-slim

LABEL org.opencontainers.image.title="elx-rail-gtfs-engine"
LABEL org.opencontainers.image.description="Motor GTFS y horarios en tiempo real para Cercanías C-1 y AVE en Elche (renfe.elchesemueve.com)"
LABEL org.opencontainers.image.url="https://renfe.elchesemueve.com"
LABEL org.opencontainers.image.source="https://github.com/elchesemueve/elx-rail-gtfs-engine"
LABEL org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Instala el paquete directamente desde PyPI (o usa "COPY . . && pip install --no-cache-dir ." si prefieres el código local)
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir elx-rail-gtfs-engine

# Usuario no root por seguridad
RUN useradd --create-home appuser
USER appuser

# Ajusta el comando por defecto según el entrypoint/CLI real de tu paquete
CMD ["python", "-c", "import elx_rail_gtfs_engine; print('elx-rail-gtfs-engine listo')"]
