# syntax=docker/dockerfile:1

# --- Stage 1: Build dependencies (if any) ---
FROM node:20-alpine AS deps
WORKDIR /app
# Copy only package.json and package-lock.json if present, for dependency install
COPY --link package.json ./
# If you use lock files, uncomment the next line
# COPY --link package-lock.json ./
RUN npm install --production

# --- Stage 2: Final image ---
FROM node:20-alpine AS final
WORKDIR /app

# Create a non-root user and group
RUN addgroup -S diffuser && adduser -S diffuser -G diffuser

# Copy installed node_modules from deps stage
COPY --link --from=deps /app/node_modules ./node_modules
# Copy all JS scripts from Diff-Scripts (no lock files, no .env, no .git, etc)
COPY --link diff-doc.js diff-ppt.js diff-xls.js diff-zip.js merge-doc.js ./

USER diffuser

# Default command (change as needed)
CMD ["node", "diff-doc.js"]

# --- Notes ---
# - Add a .dockerignore file to exclude .git/, .env, lock files, IDE configs, etc.
# - If you need to run a different script, override CMD or use docker run ... node <script.js>
