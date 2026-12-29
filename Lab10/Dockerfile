ARG NODE_VERSION=22.21.0
FROM node:${NODE_VERSION}-alpine

ENV NODE_ENV=production
WORKDIR /usr/src/app

# install dependencies first, so this layer is cached when only the code changes
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

# run as a normal user, not root
USER node

COPY . .

EXPOSE 5000
CMD ["node", "server.js"]
