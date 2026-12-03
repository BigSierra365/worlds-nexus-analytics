# Imagen única para master, workers y JupyterLab (misma versión de Spark, Java y Python en todos).
# Base: la de la Clase 25 + Delta Lake y librerías del proyecto Worlds Nexus.
FROM spark:4.1.4-scala2.13-java17-python3-ubuntu

USER root

ARG SPARK_VERSION=4.1.4
ARG SCALA_VERSION=2.13.17
ARG ALMOND_VERSION=0.14.5
# Delta 4.3.0 verificado con Spark 4.1.4 (la 4.2.0 falla: NoClassDefFoundError IgnoreCachedData).
ARG DELTA_VERSION=4.3.0

ENV HOME=/home/spark \
    COURSIER_CACHE=/opt/coursier/cache \
    PYSPARK_PYTHON=python3 \
    PYSPARK_DRIVER_PYTHON=python3 \
    PIP_BREAK_SYSTEM_PACKAGES=1 \
    PIP_NO_CACHE_DIR=1

# 1. Utilidades del sistema
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates python3-pip \
 && rm -rf /var/lib/apt/lists/*

# 2. Comprobar que la versión de Scala de Spark es la esperada por el kernel de Scala
RUN test -f /opt/spark/jars/scala-library-${SCALA_VERSION}.jar \
 || (echo "ERROR: esta imagen de Spark no usa Scala ${SCALA_VERSION}. Versión encontrada:" \
     && ls /opt/spark/jars/scala-library-*.jar && exit 1)

# 3. PySpark: se usa el que viene con Spark (misma versión exacta que el clúster)
RUN SITE=$(python3 -c "import site; print(site.getsitepackages()[0])") \
 && PY4J=$(ls /opt/spark/python/lib/py4j-*-src.zip) \
 && printf "/opt/spark/python\n%s\n" "$PY4J" > "$SITE/pyspark_spark_home.pth" \
 && python3 -c "import pyspark; print('PySpark', pyspark.__version__)"

# 4. JupyterLab y librerías de Python (+ gráficos y tests del proyecto)
RUN python3 -m pip install "jupyterlab>=4,<5" ipykernel "pandas>=2.2,<3" "pyarrow>=15" \
      "matplotlib>=3.8,<4" "plotly>=5,<6" "pyyaml>=6,<7" "pytest>=8,<9" \
 && jupyter --version

# 5. Kernel de Scala (Almond) para la misma versión de Scala que usa Spark
RUN mkdir -p /opt/coursier \
 && curl -fL -o /opt/coursier/coursier https://github.com/coursier/launchers/raw/master/coursier \
 && chmod +x /opt/coursier/coursier \
 && /opt/coursier/coursier launch --use-bootstrap "almond:${ALMOND_VERSION}" --scala "${SCALA_VERSION}" -- \
      --install --global --id scala --display-name "Scala ${SCALA_VERSION} (Spark ${SPARK_VERSION})" \
 && /opt/coursier/coursier fetch "org.apache.spark:spark-sql_2.13:${SPARK_VERSION}" > /dev/null \
 && chmod -R a+rwX /opt/coursier \
 && python3 -c "import json; p='/usr/local/share/jupyter/kernels/scala/kernel.json'; k=json.load(open(p)); i=k['argv'].index('--connection-file'); k['argv'][i:i]=['--output-dir', '/tmp/clases_notebook']; json.dump(k, open(p, 'w'), indent=2)" \
 && chmod -R a+rX /usr/local/share/jupyter/kernels

# 6. Delta Lake: JARs en el classpath de TODOS los contenedores (master, workers, jupyter)
#    + API Python de Delta (sin dependencias: PySpark ya viene con Spark, no se reinstala).
RUN curl -fL -o /opt/spark/jars/delta-spark_4.1_2.13-${DELTA_VERSION}.jar \
      https://repo1.maven.org/maven2/io/delta/delta-spark_4.1_2.13/${DELTA_VERSION}/delta-spark_4.1_2.13-${DELTA_VERSION}.jar \
 && curl -fL -o /opt/spark/jars/delta-storage-${DELTA_VERSION}.jar \
      https://repo1.maven.org/maven2/io/delta/delta-storage/${DELTA_VERSION}/delta-storage-${DELTA_VERSION}.jar \
 && python3 -m pip install --no-deps "delta-spark==${DELTA_VERSION}" \
 && python3 -m pip install "importlib-metadata>=1" \
 && python3 -c "import delta; print('delta-spark python OK')"

# 7. Logs de Spark menos verbosos (nivel WARN)
RUN mkdir -p /opt/spark/conf \
 && if [ -f /opt/spark/conf/log4j2.properties.template ]; then \
      cp /opt/spark/conf/log4j2.properties.template /opt/spark/conf/log4j2.properties \
      && sed -i 's/^rootLogger.level = info/rootLogger.level = warn/' /opt/spark/conf/log4j2.properties; \
    else \
      { echo 'rootLogger.level = warn'; \
        echo 'rootLogger.appenderRef.stdout.ref = console'; \
        echo 'appender.console.type = Console'; \
        echo 'appender.console.name = console'; \
        echo 'appender.console.target = SYSTEM_ERR'; \
        echo 'appender.console.layout.type = PatternLayout'; \
        echo 'appender.console.layout.pattern = %d{yy/MM/dd HH:mm:ss} %p %c{1}: %m%n%ex'; \
      } > /opt/spark/conf/log4j2.properties; \
    fi

# 8. Carpetas de trabajo con permisos para el usuario spark
RUN mkdir -p /home/spark/notebooks /opt/datos /opt/metastore /opt/proyecto \
 && chown -R spark:spark /home/spark /opt/datos /opt/metastore /opt/proyecto \
 && (usermod -d /home/spark spark || true)

USER spark
WORKDIR /home/spark
