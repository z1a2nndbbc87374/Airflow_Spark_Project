FROM bitnami/spark:3.3.2

USER root
RUN apt-get update && apt-get install -y curl openjdk-11-jdk python3-pip \
    && pip install --no-cache-dir python-dotenv pyspark pandas \
    && ln -s /opt/bitnami/spark /opt/spark || true

ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
USER 1001
