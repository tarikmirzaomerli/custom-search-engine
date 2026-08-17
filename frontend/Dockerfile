# Stage 1: Build React + TypeScript Production Bundle
FROM node:20-alpine AS build

WORKDIR /app

# Copy dependency declarations
COPY package.json package-lock.json ./
RUN npm ci

# Copy frontend source files
COPY . ./

# Build production assets
ARG VITE_API_BASE_URL=""
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

RUN npm run build

# Stage 2: Serve Production Assets via Nginx Reverse Proxy
FROM nginx:alpine AS runtime

# Copy custom Nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy compiled static assets from build stage
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
