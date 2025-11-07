# syntax=docker/dockerfile:1

ARG NODE_VERSION=22-alpine       # 22.16.0 tag doesn’t exist yet
FROM node:${NODE_VERSION} AS base
WORKDIR /usr/src/app

# ---------- deps ----------
FROM base AS deps
COPY package*.json ./
RUN npm ci --omit=dev            # prod deps only

# ---------- build ----------
FROM deps AS build
COPY . .
RUN npm ci                       # now install dev deps (vite) for build
RUN npm run build                # dist/ or build/ appears

# ---------- runtime ----------
FROM node:${NODE_VERSION} AS runtime
WORKDIR /usr/src/app
ENV NODE_ENV=production


# Copy prod deps *and* built bundle
COPY --from=deps /usr/src/app/node_modules ./node_modules
COPY --from=build /usr/src/app/dist ./dist

# Use a tiny static-file server instead of vite
RUN npm install --global serve@latest
USER node
EXPOSE 3000
CMD ["serve", "-s", "dist", "-l", "3000"]