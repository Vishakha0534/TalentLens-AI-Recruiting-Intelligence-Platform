# Frontend Dockerfile
FROM node:18-alpine

WORKDIR /app

# Install deps
COPY package.json package-lock.json* /app/
RUN npm install

# Copy source code
COPY . /app

EXPOSE 5173

CMD ["npm", "run", "dev"]
