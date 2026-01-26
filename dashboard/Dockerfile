# Build stage
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./
RUN npm install

# Copy source
COPY . .

# Accept build arg for API URL
ARG VITE_API_URL=/api
ENV VITE_API_URL=$VITE_API_URL

# Build
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built files
COPY --from=builder /app/build /usr/share/nginx/html

# Nginx configuration for SPA with SSE support
RUN echo 'server { \
    listen 80; \
    server_name _; \
    root /usr/share/nginx/html; \
    index index.html; \
    location / { \
        try_files $uri $uri/ /index.html; \
    } \
    location /api/events { \
        proxy_pass http://172.17.0.1:8080/api/events; \
        proxy_http_version 1.1; \
        proxy_set_header Connection ""; \
        proxy_set_header Host $host; \
        proxy_set_header Cache-Control no-cache; \
        proxy_buffering off; \
        proxy_cache off; \
        proxy_read_timeout 86400s; \
        add_header X-Accel-Buffering no; \
        add_header Cache-Control no-cache; \
    } \
    location /api { \
        proxy_pass http://172.17.0.1:8080/api; \
        proxy_http_version 1.1; \
        proxy_set_header Connection ""; \
        proxy_set_header Host $host; \
        proxy_buffering off; \
        proxy_cache off; \
        proxy_read_timeout 3600s; \
        add_header Cache-Control "no-cache"; \
    } \
}' > /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
