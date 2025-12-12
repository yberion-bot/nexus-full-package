## Running Diff-Scripts with Docker

This project provides Docker support for the `Diff-Scripts` directory, which contains JavaScript-based diff and merge utilities. The Docker setup is tailored for these scripts and uses Node.js 20 (Alpine) as the base image.

### Project-Specific Docker Requirements
- **Node.js Version:** 20 (Alpine)
- **Dependencies:** If a `package.json` is present in `Diff-Scripts`, production dependencies are installed via `npm install --production`.
- **User:** Scripts run as a non-root user (`diffuser`) for security.

### Environment Variables
- No environment variables are required by default. If you need to use environment variables, uncomment the `env_file` line in the Docker Compose file and provide a `.env` file in `Diff-Scripts`.

### Build and Run Instructions
1. **Build the Docker Image:**
   - The Docker Compose file is configured to build the image from the `Diff-Scripts` directory using the provided Dockerfile.
2. **Run the Service:**
   - By default, the container runs `diff-doc.js`. To run a different script, override the `CMD` in the Dockerfile or use `docker run ... node <script.js>`.
3. **Start with Docker Compose:**
   - From the project root, run:
     ```sh
     docker compose up --build js-diff-scripts
     ```

### Special Configuration
- **.dockerignore:** Add a `.dockerignore` file to `Diff-Scripts` to exclude unnecessary files (e.g., `.git/`, `.env`, lock files, IDE configs).
- **Volumes:** If your scripts require persistent data, add volume mounts in the Compose file.
- **Custom Commands:** To run a different script, modify the `CMD` in the Dockerfile or use Docker's command override.

### Ports
- **No ports are exposed by default.** If your scripts require network access, update the Compose file to expose the necessary ports.

---
_This section was added/updated to reflect the current Docker setup for the Diff-Scripts utilities. Please ensure your local configuration matches these instructions for a smooth development experience._
