# Stage 1: Build the app
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package.json and tsconfig first (cache dependencies)
COPY package*.json tsconfig*.json ./

RUN npm install

# Copy the rest of the code and build
COPY . .

RUN npm run build

# Stage 2: Serve the build with Nginx
FROM nginx:alpine

# Remove default Nginx files
RUN rm -rf /usr/share/nginx/html/*

# Copy build output to Nginx
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]