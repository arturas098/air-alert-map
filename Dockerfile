# syntax=docker/dockerfile:1
FROM python:3.12-slim AS web-build
WORKDIR /app
COPY web/ web/
COPY vendor/ vendor/
COPY data/map.topo.json data/map.topo.json
COPY tools/build.py tools/build.py
COPY deploy/build_web.py deploy/build_web.py
RUN python deploy/build_web.py && python tools/build.py

FROM python:3.12-slim AS collector
WORKDIR /app
RUN groupadd -g 10001 alerts && useradd -u 10001 -g alerts -M -s /usr/sbin/nologin alerts \
    && install -d -o alerts -g alerts -m 0755 /state /state/public \
    && install -d -o alerts -g alerts -m 0700 /state/private
COPY collector/ collector/
COPY data/regions.json data/ltlv.json data/
COPY deploy/serve_collector.py deploy/serve_collector.py
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 UA_CACHE_DIR=/state/private
USER 10001:10001
CMD ["python", "deploy/serve_collector.py"]

FROM nginxinc/nginx-unprivileged:stable-alpine AS web
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=web-build /app/index.html /app/tv.html /usr/share/nginx/html/
EXPOSE 8080
