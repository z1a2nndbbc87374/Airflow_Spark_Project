FROM apache/airflow:2.7.2

# ---------- Install system dependencies as root ----------
USER root

# Install Java for Spark + Docker CLI
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        openjdk-11-jdk \
        curl \
        docker.io && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set Java environment variables
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

# ---------- Switch to airflow user for Python dependencies ----------
USER airflow

# Copy and install Python dependencies
COPY --chown=airflow:airflow ./requirements.txt /requirements.txt
RUN pip install --default-timeout=100 --retries=10 --no-cache-dir -r /requirements.txt
