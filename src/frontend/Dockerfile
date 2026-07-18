FROM node:20-alpine AS builder

WORKDIR /build
COPY package.json package-lock.json* ./
RUN npm ci
COPY . .
RUN npm run build

# nginxinc/nginx-unprivileged runs as a non-root user out of the box and
# listens on 8080 instead of 80, avoiding the usual root-bind-to-80 problem.
FROM nginxinc/nginx-unprivileged:1.27-alpine

COPY --from=builder /build/dist /usr/share/nginx/html
COPY nginx.conf.template /etc/nginx/templates/default.conf.template

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -qO- http://localhost:8080/ >/dev/null || exit 1
