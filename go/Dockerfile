FROM golang:1.25-bookworm AS builder

WORKDIR /opt/app

COPY go.mod go.sum ./
RUN go mod download

COPY . .

RUN CGO_ENABLED=0 GOOS=linux go build -o app .

FROM debian:bookworm-slim

RUN apt-get update \
  && DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/app

COPY --from=builder /opt/app/app .
COPY etc/.env ./etc/.env

EXPOSE 8080

CMD ["./app"]
