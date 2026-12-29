# 1. build the React app with Node
FROM node:22.21.0-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# Vite puts this value inside the built files
ARG VITE_API_URL
RUN npm run build

# 2. serve the built files with Caddy
FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/dist /srv
