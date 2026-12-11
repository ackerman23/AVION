FROM eclipse-temurin:21-jre-jammy

ARG YAMCS_VERSION=5.14.2
ARG TARGETARCH

RUN apt-get update \
  && apt-get install -y --no-install-recommends curl ca-certificates tar \
  && rm -rf /var/lib/apt/lists/*

RUN set -eu; \
  case "${TARGETARCH}" in \
    arm64) ARCH="aarch64" ;; \
    amd64) ARCH="x86_64" ;; \
    *) echo "Unsupported TARGETARCH: ${TARGETARCH}" >&2; exit 1 ;; \
  esac; \
  mkdir -p /opt/yamcs /opt/yamcs/data /opt/yamcs/etc /opt/yamcs/mdb; \
  curl -fsSL "https://github.com/yamcs/yamcs/releases/download/yamcs-${YAMCS_VERSION}/yamcs-${YAMCS_VERSION}-linux-${ARCH}.tar.gz" \
    | tar -xz -C /opt/yamcs --strip-components=1

COPY etc/ /opt/yamcs/etc/
COPY mdb/ /opt/yamcs/mdb/

RUN useradd -r -u 10002 -d /opt/yamcs yamcs \
  && chown -R yamcs:yamcs /opt/yamcs

USER yamcs
WORKDIR /opt/yamcs

EXPOSE 8090 10015/udp

CMD ["/opt/yamcs/bin/yamcsd", "--etc-dir", "/opt/yamcs/etc", "--data-dir", "/opt/yamcs/data"]
