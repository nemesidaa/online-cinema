FROM golang:1.25-bookworm

RUN apt-get update \
  && DEBIAN_FRONTEND=noninteractive \
  && apt-get install -y net-tools netcat-traditional curl \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/*

RUN mkdir --parents /opt/app

WORKDIR /opt/app

COPY . /opt/app/

RUN go mod tidy

RUN go build -o app

RUN export $(grep -v '^#' etc/.env | xargs)

RUN ./app

