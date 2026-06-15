FROM postgres:16-alpine

RUN apk add --no-cache --virtual .build-deps \
    postgresql-contrib \
    && rm -rf /var/cache/apk/*

COPY init.sql /docker-entrypoint-initdb.d/init.sql

RUN chmod 755 /docker-entrypoint-initdb.d/*.sql

LABEL version="1.0" \
      description="PostgreSQL with custom initialization scripts"

CMD ["postgres"]