# Fundamental Analysis App

A containerized platform for automated stock evaluation. Track and analyze market data efficiently using data-driven insights with persistent local storage — consistent across any machine.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Running the App](#running-the-app)
- [Accessing the Interface](#accessing-the-interface)
- [Maintenance](#maintenance)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, make sure the following are installed on your system:

| Tool | Purpose |
|------|---------|
| [Docker & Docker Compose](https://docs.docker.com/get-docker/) | Runs the application in an isolated container |
| [Git](https://git-scm.com/) | Clones the repository |

---

## Installation

Clone the repository and navigate into the project directory:

```bash
git clone git@github.com:yogesh1025/Fundamental-Analysis-App.git
cd Fundamental-Analysis-App
```

---

## Running the App

This project uses Docker Compose to handle environment orchestration. A single command builds the image and starts the application:

```bash
docker-compose up -d --build
```

**What this does:**
- `--build` — Rebuilds the Docker image, picking up any changes to your `Dockerfile` or `requirements.txt`
- `-d` — Runs the container in detached (background) mode

> **Note:** On first run, Docker will install all Python dependencies from `requirements.txt`. This may take a moment.

---

## Accessing the Interface

Once the container is running, open your browser and navigate to:

```
http://localhost:8501
```

---

## Maintenance

### View live logs

Use this to monitor the app or diagnose startup failures:

```bash
docker-compose logs -f app
```

The `-f` flag streams new log output in real time. Press `Ctrl+C` to exit.

### Stop the application

```bash
docker-compose down
```

This stops the running containers and removes the networks created by Docker Compose.

---

## Data Persistence

The `docker-compose.yml` mounts your local project folder into the container (`.:/app`). This means:

- The `stockwise.db` database file lives on your host machine, not inside the container.
- Your data survives container restarts, rebuilds, and deletions.
- Changes made by the app are immediately reflected in your local directory.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| **App can't find the database** | Ensure `stockwise.db` exists in the project root before running `docker-compose up` |
| **Port 8501 already in use** | Edit the `ports` section in `docker-compose.yml` to use a different host port (e.g., `8502:8501`) |
| **Permission errors on the database** | Ensure your host user has read/write access to `stockwise.db` |
| **Container fails to start** | Run `docker-compose logs -f app` to inspect the error output |

---

## Project Structure

```
Fundamental-Analysis-App/
├── docker-compose.yml   # Service orchestration
├── Dockerfile           # Container image definition
├── requirements.txt     # Python dependencies
├── stockwise.db         # Local SQLite database (auto-created on first run)
└── ...
```

---

## License

This project is maintained by [yogesh1025](https://github.com/yogesh1025). See the repository for license details.
