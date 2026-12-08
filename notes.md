# Docker Basics & Networking Notes

## 1. What is Docker?
* **Core Idea:** Packages an application and all its dependencies (code, libraries, settings) into an isolated, lightweight box called a **container** so it runs identically anywhere.
* **Key Benefits:**
  * Eliminates *"it works on my machine"* problems.
  * **Complete Isolation:** You can run conflicting versions side-by-side (e.g., `redis:1.0` and `redis:20`) on the same laptop without collisions.
  * **Cross-OS Compatibility:** Linux containers run natively on Linux, and run on Windows/macOS via a lightweight background Linux VM inside Docker Desktop.

---

## 2. Containers vs. Virtual Machines

| Feature | Virtual Machine (VM) | Docker Container |
| :--- | :--- | :--- |
| **OS Kernel** | Boots a full, separate guest OS | Shares the host machine's OS kernel |
| **Size & Speed** | Heavy (GBs), slow to boot | Lightweight (MBs), starts in seconds |
| **Resource Usage** | High RAM and CPU overhead | Minimal overhead |

---

## 3. Essential Commands

| Command | Description |
| :--- | :--- |
| `docker run hello-world` | Pulls the tiny test image from Docker Hub, runs a container to verify your setup, prints a message, and exits. |
| `docker run -d -p 8080:80 nginx` | Runs an Nginx web server container in the background (`-d`) and maps laptop port `8080` to container port `80`. |
| `docker ps` | Lists currently running containers. |
| `docker ps -a` | Lists **all** containers (both running and stopped/exited). |
| `docker images` | Lists all Docker images downloaded on your hard drive. |
| `docker stop <id_or_name>` | Cleanly stops a running container. |

---

## 4. Ports & Port Mapping (`-p HOST:CONTAINER`)
* **What are Ports?** Think of your IP address (`localhost` / `127.0.0.1`) as an apartment building and **ports (`1`–`65535`)** as apartment numbers so multiple network apps don't collide.
* **Why Map Ports?** By default, a container is a locked room. `-p 8080:80` acts like call-forwarding:
  ```text
  Browser (localhost:8080) ──► Laptop Port 8080 ──[Docker Tunnel]──► Container Port 80 (Nginx)
  ```
  * **Left (`8080` = Host Port):** The port you open on your laptop (`localhost:8080`). You can choose any free port.
  * **Right (`80` = Container Port):** The fixed port the app listens on *inside* the container.
* **Avoiding Conflicts:** Two containers can both use port `80` internally as long as you map them to different host ports externally (e.g., `-p 8080:80` and `-p 8081:80`).

---

## 5. Web Servers & Nginx
* **Web Server:** A program (like a restaurant waiter) that listens for HTTP requests from a browser and sends back website files (HTML, CSS, images, etc.).
* **Nginx:** A fast, lightweight web server often used in Docker to serve websites or act as a **reverse proxy** (routing incoming traffic to different containers).
* **Why Run Multiple Nginx Containers?** Usually one is enough, unless you want complete isolation for separate websites, safe version testing, or different security/network rules.
# Docker Container Lifecycle

The **container lifecycle** covers the full journey of a container—from creating and running it, to inspecting its logs, stopping it, and removing it cleanly.

---

## Step-by-Step Workflow

| Step | Command / Action | What It Does |
| :--- | :--- | :--- |
| **1. Create & Start** | `docker run -d --name web -p 8080:80 nginx` | Creates and starts the container in the background (`-d`), names it `web` (`--name`), and maps laptop port `8080` to container port `80` (`-p`). |
| **2. Verify / Use** | Open `localhost:8080` in browser | Tests the live connection and loads the `"Welcome to nginx!"` page served from inside `web`. |
| **3. Check Status** | `docker ps` | Lists currently **running** containers, showing uptime and active port mappings (`0.0.0.0:8080->80/tcp`). |
| **4. Inspect Logs** | `docker logs web` | Displays console output and HTTP access logs from inside `web` (e.g., `GET / 200` from your browser visit). Use `-f` to follow live logs. |
| **5. Stop** | `docker stop web` | Gracefully shuts down the running container. `localhost:8080` stops responding, and `web` moves from running (`docker ps`) to stopped (`docker ps -a`). |
| **6. Remove** | `docker rm web` | Permanently deletes the stopped container instance and frees up the name `web` for reuse. |

---

## Key Takeaways
* **`--name` makes management easy:** Naming a container (`--name web`) lets you run `logs`, `stop`, and `rm` using `web` instead of looking up a random container ID or auto-generated name.
* **`stop` vs. `rm`:**
  * `docker stop` pauses/shuts down the container, but it still exists on disk (visible in `docker ps -a`) and can be restarted with `docker start web`.
  * `docker rm` deletes the container completely (a container must be stopped before removing it, unless you force it with `docker rm -f web`).
* **Containers vs. Images:** Removing a container (`docker rm web`) **does not** delete the downloaded `nginx` image—it stays cached on your disk so launching a new container later is instant.

# FastAPI & Uvicorn Setup Notes

## 1. Project & Virtual Environment Setup

A virtual environment (`venv`) isolates project dependencies from your system-wide Python installation.

```bash
# 1. Create nested project folders (-p creates parent directories automatically)
mkdir -p deploy-manager/sample-app
cd deploy-manager/sample-app

# 2. Create and activate the virtual environment
python3 -m venv venv
source venv/bin/activate   # Prompt will show (venv) when active

# 3. Install FastAPI and Uvicorn, then lock dependencies into requirements.txt
pip install fastapi uvicorn
pip freeze > requirements.txt
```

---

## 2. How Nginx, Uvicorn, and FastAPI Fit Together

* **FastAPI (The App / Chef):** Python framework where you define routes and business logic. Returning a Python `dict` automatically converts it to JSON with HTTP status `200 OK` by default.
* **Uvicorn (ASGI Server / Translator):** Python web server that listens on a port (`8000` by default), translates incoming HTTP requests into Python function calls, and sends back JSON responses. *(Nginx alone cannot execute Python code.)*
* **Nginx (Reverse Proxy / Front-Door Host):** Often placed in front of Uvicorn in production (`Browser -> Nginx -> Uvicorn -> FastAPI`) to handle SSL/HTTPS, static files, and routing.

---

## 3. Writing `main.py`

### Conventions
* Use **`snake_case`** and `<action>_<resource>` names for route functions (e.g., `get_version`, `get_health`), as FastAPI uses them to generate readable titles in `/docs`.
* Leave spaces around `=` (`app = FastAPI()`) and two blank lines before functions (PEP 8).

### Complete Code (`main.py`)
```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def get_version():
    return {"version": "1.0"}


@app.get("/health")
def get_health():
    return {"status": "ok"}
```

---

## 4. Running & Testing the App

### Start the Development Server
```bash
uvicorn main:app --reload
```
* **`main`**: Refers to `main.py`.
* **`app`**: Refers to `app = FastAPI()` inside `main.py`.
* **`--reload`**: Automatically restarts the server when you save code changes.
* **Why Port `8000`?** Uvicorn's default port—it is above `1024` (so it doesn't require `sudo`/root privileges on Linux) and avoids colliding with standard port `80`.

### Test with `curl` (in a second terminal tab)
```bash
# Fetch response body only
curl localhost:8000

# Fetch HTTP headers + response body (-i = --include)
curl -i localhost:8000/health
```
* **`localhost` (`127.0.0.1`)**: Your machine's local loopback address.
* **Understanding `HTTP/1.1 200 OK`**:
  * `HTTP/1.1`: The HTTP protocol version used between `curl` and Uvicorn.
  * `200`: Status code indicating success.
  * `OK`: Human-readable status text.

### Test in the Browser
* **Root route:** `http://localhost:8000/` → `{"version": "1.0"}`
* **Health route:** `http://localhost:8000/health` → `{"status": "ok"}`
* **Interactive API Docs (auto-generated):** `http://localhost:8000/docs`
# Packaging a FastAPI App into a Docker Image — Detailed Notes

This guide covers taking a local Python FastAPI app (`main.py` + `requirements.txt`), packaging it into a reusable Docker image (`sample-app:1.0`) using a `Dockerfile`, and running it as a live container (`app1`).

---

## 1. Preparing the Build Context (`.dockerignore`)

Before building an image, create a plain-text file named `.dockerignore` in the same folder as your `Dockerfile`. When Docker copies files into the image (`COPY . .`), it automatically skips everything listed here.

```bash
cat <<EOF > .dockerignore
venv
__pycache__
*.pyc
.git
.env
EOF
```

### Why `.dockerignore` Matters
* **`venv`:** Prevents copying hundreds of megabytes of local Ubuntu virtual environment files into the container (which bloats the image and breaks Linux container paths).
* **`__pycache__` & `*.pyc`:** Excludes locally compiled Python bytecode.
* **`.git` & `.env`:** Keeps local version history and sensitive environment secrets out of the image.

---

## 2. Writing the `Dockerfile`

A `Dockerfile` (capital `D`, no file extension) is a top-to-bottom recipe of instructions that Docker executes step-by-step to assemble an image.

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Line-by-Line Breakdown

| Instruction | What It Does | Key Details & Pitfalls |
| :--- | :--- | :--- |
| **`FROM python:3.12-slim`** | Pulls a minimal Linux base image with Python 3.12 pre-installed. | Format is `<repository>:<tag>` (`python:3.12-slim`, **not** `python-3.12:slim`). |
| **`WORKDIR /app`** | Creates `/app` inside the image and sets it as the active working folder. | Every subsequent `COPY`, `RUN`, and `CMD` runs inside `/app`. |
| **`COPY requirements.txt .`** | Copies `requirements.txt` from your laptop into `/app` inside the image. | Requires **two** arguments (`<source> <destination>`). Copied *before* `main.py` so Docker caches the `pip install` layer when you only edit Python code later. |
| **`RUN pip install --no-cache-dir -r requirements.txt`** | Runs at **build time** to install FastAPI and Uvicorn inside the image. | `--no-cache-dir` avoids storing downloaded wheel caches inside the image, keeping it smaller. |
| **`COPY . .`** | Copies all remaining project files (like `main.py`) into `/app`. | First `.` = current laptop folder; second `.` = container's `/app` folder. Respects `.dockerignore`. |
| **`CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]`** | Sets the default startup command executed at **run time** when a container starts. | Requires a space after `CMD` and JSON array syntax (`exec` form) so `docker stop` shuts down Uvicorn cleanly. |

---

## 3. Crucial Concepts Explained

### Why `--host 0.0.0.0` is Required Inside a Container (and Why `127.0.0.1` Fails)
A Docker container behaves like a separate miniature computer with its own private network card (e.g., `172.17.0.2`) and its own internal loopback (`127.0.0.1`):
* **`127.0.0.1` (Loopback):** Only accepts connections originating *from inside that exact same container*. Even with `-p 8001:8000`, Docker forwards traffic to the container's virtual Ethernet IP (`172.17.0.2:8000`), so Uvicorn listening on `127.0.0.1` ignores it and `curl` fails.
* **`0.0.0.0` (All Interfaces):** Tells Uvicorn to listen on **every** network interface owned by the container (`127.0.0.1` + `172.17.0.2`), opening the door so Docker can forward traffic from your laptop's port `8001` into port `8000`.
* **Why `--reload` is removed:** Inside a container, code is frozen at build time rather than edited live, and `--reload` adds unnecessary CPU/RAM overhead.

### Build Time vs. Run Time (Why You Didn't Start Uvicorn Manually)
* **Build Time (`docker build`):** Executes `FROM`, `WORKDIR`, `COPY`, and `RUN` to create a frozen image snapshot (`sample-app:1.0`). It does **not** run `CMD` yet—it simply stores `CMD` inside the image's metadata.
* **Run Time (`docker run`):** Launches a container (`app1`) from the image and **immediately executes the saved `CMD`** (`uvicorn ...`) automatically in the background.

---

## 4. Build, Run & Verification Commands

```bash
# 1. Build the image (-t tags it as name:version; trailing . is the build context)
docker build -t sample-app:1.0 .

# (Optional) If Docker's bridge MTU causes SSL timeouts during pip install:
# docker build --network=host -t sample-app:1.0 .

# 2. Verify the built image exists locally
docker images

# 3. Start a container named 'app1' in the background, mapping host 8001 -> container 8000
docker run -d --name app1 -p 8001:8000 sample-app:1.0

# 4. Inspect Uvicorn's live startup and request logs inside the container
docker logs app1

# 5. Test both routes from your host machine
curl localhost:8001/
curl -i localhost:8001/health
```

### Traffic Flow Summary
```text
curl localhost:8001/health ──► Host Port 8001 ──[Docker Port Map]──► Container Port 8000 (0.0.0.0) ──► Uvicorn ──► FastAPI
```
# Multi-Version Builds, Simulated Failures & Blue-Green Foundations

This step demonstrates how Docker images act as immutable version snapshots, how to simulate an unhealthy release (`HTTP 500`) in FastAPI, and how to run multiple versions side-by-side—the core concept behind **blue-green deployments**.

---

## 1. Why Images Are Immutable Snapshots

* When you run `docker build -t sample-app:1.0 .`, Docker freezes the current state of `main.py` inside the `sample-app:1.0` image.
* Editing `main.py` afterward and building with a **new tag** (`-t sample-app:2.0`, `-t sample-app:3.0`) creates brand-new, independent images without modifying `sample-app:1.0` or affecting already-running containers (`app1`).
* **Layer Caching:** Because `requirements.txt` didn't change between versions, Docker reuses the cached `pip install` layer and rebuilds `:2.0` and `:3.0` almost instantaneously.

---

## 2. Building Multiple Versions (`1.0`, `2.0`, and Broken `3.0`)

### Version `2.0` (Healthy Release)
1. Update `main.py` so `GET /` returns `{"version": "2.0"}` while `GET /health` still returns `{"status": "ok"}`.
2. Build the new image tag:
   ```bash
   docker build -t sample-app:2.0 .
   ```

### Version `3.0` (Intentionally Broken Release — Status `500`)
To simulate a bad release that a deployment manager must catch and reject before routing user traffic to it, raise an `HTTPException` with status code `500` in `main.py`:

```python
from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/")
def get_version():
    return {"version": "3.0"}


@app.get("/health")
def get_health():
    raise HTTPException(status_code=500, detail="unhealthy")
```

Build the broken image tag:
```bash
docker build -t sample-app:3.0 .
```

*(Note: Another valid way to return a custom status code with custom JSON in FastAPI is `JSONResponse(status_code=500, content={"status": "unhealthy"})`.)*

---

## 3. Running All Versions Side-by-Side (Blue-Green Seed)

Because each container is isolated and mapped to its own host port, multiple versions of the same app can run simultaneously on one machine:

```bash
# Start v2.0 on host port 8002 (assuming v1.0 / app1 is already running on 8001)
docker run -d --name app2 -p 8002:8000 sample-app:2.0

# Start broken v3.0 on host port 8003
docker run -d --name app3 -p 8003:8000 sample-app:3.0
```

### Container & Port Matrix

| Container Name | Image Tag | Host → Container Port | `GET /` Response | `GET /health` Response |
| :--- | :--- | :--- | :--- | :--- |
| **`app1`** (Blue / Live) | `sample-app:1.0` | `8001:8000` | `{"version":"1.0"}` | `200 OK` (`{"status":"ok"}`) |
| **`app2`** (Green / New) | `sample-app:2.0` | `8002:8000` | `{"version":"2.0"}` | `200 OK` (`{"status":"ok"}`) |
| **`app3`** (Broken Release) | `sample-app:3.0` | `8003:8000` | `{"version":"3.0"}` | `500 Internal Server Error` (`{"detail":"unhealthy"}`) |

---

## 4. Verification Commands

```bash
# Confirm all three images exist locally
docker images

# Verify v1.0 and v2.0 are alive side-by-side
curl localhost:8001/
curl localhost:8002/

# Verify v3.0 fails its health check with HTTP 500 (-i shows status headers)
curl -i localhost:8003/health
```

### How This Connects to Blue-Green Deployment
1. **Blue (`app1` on `8001`)** serves live users.
2. **Green (`app2` on `8002`)** is booted alongside Blue and probed via `/health`. Since it returns `200 OK`, traffic can safely switch from `8001` → `8002`, and `app1` can then be retired with **zero downtime**.
3. When deploying **`app3` on `8003`**, `/health` returns `500 Internal Server Error`—signaling the deployment manager to abort the switch, destroy `app3`, and keep live traffic safely on `app2`.

Because blue and green have no -p ports mapped to your laptop, you cannot run curl localhost:8000 from your Ubuntu terminal. Instead, you spin up a temporary container inside kadavu-net to knock on blue:8000 and green:8000 from the inside:

# Deep-Dive Notes: Nginx Reverse Proxy, Ports, Volume Mounts & Blue-Green Safety

These notes cover everything after the initial networking summary—including every specific doubt, command syntax detail, and real-world pitfall encountered during Exercises B through E.

---

## 1. Complete Architecture & How Channels (Ports) Work

Think of **ports (`1`–`65535`) as numbered communication channels**, and each Docker container as a separate miniature computer with its own private set of 65,535 channels.

```text
Your Laptop (Ubuntu) — Channel 8080
       │
       ▼  [-p 8080:80] (The ONLY outside door into kadavu-net)
┌─────────────────────────────────────────────────────────────────┐
│  kadavu-net (Private Docker Network + Built-in DNS Phonebook)   │
│                                                                 │
│   ┌──────────────────────┐                                      │
│   │ kadavu-proxy (Nginx) │  Channel 80 open (listen 80;)        │
│   └──────────┬───────────┘                                      │
│              │  proxy_pass http://blue:8000;                    │
│              ▼                                                  │
│   ┌──────────────────────┐   ┌──────────────────────┐           │
│   │   blue (app v1.0)    │   │   green (app v2.0)   │           │
│   │   Channel 8000 open  │   │   Channel 8000 open  │           │
│   └──────────────────────┘   └──────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

### Step-by-Step Packet Journey
1. **Your laptop sends data to `localhost:8080`:** Because you used `-p 8080:80`, Docker connects your laptop's channel `8080` directly to channel `80` of the `kadavu-proxy` container.
2. **Nginx listens on channel `80`:** Inside `kadavu-proxy`, `listen 80;` keeps channel `80` open and waiting for incoming HTTP requests.
3. **Nginx decodes & forwards to `blue`'s channel `8000`:** Nginx reads `default.conf`, looks up `blue` in `kadavu-net`'s DNS phonebook, and sends the request into `blue`'s channel `8000` (where Uvicorn is listening).
4. **Why `blue` and `green` don't collide on port `8000`:** Because they are separate containers, each has its own independent channel `8000`.
5. **Why `blue` and `green` have no `-p` flag:** Only `kadavu-proxy` needs to be reachable from your laptop (`8080`). `blue` and `green` stay locked inside `kadavu-net` so users can only reach them through the Nginx reverse proxy.

---

## 2. Line-by-Line Breakdown of `nginx/default.conf`

```nginx
server {
    listen 80;

    location / {
        proxy_pass http://blue:8000;
    }
}
```

* **`server { ... }`**: Defines a virtual web server block containing all routing rules for incoming connections.
* **`listen 80;`**: Opens port `80` *inside* the Nginx container to receive traffic mapped from host port `8080`.
* **`location / { ... }`**: Nginx's prefix-matching rule. Because every URL path starts with `/` (`/`, `/health`, `/docs`), `location /` acts as a catch-all bucket that matches **all** incoming requests and preserves the requested path when forwarding (e.g., `/health` forwards to `http://blue:8000/health`).
* **`proxy_pass http://blue:8000;`**: Tells Nginx to act as a reverse proxy—forwarding the request to `blue:8000` and returning `blue`'s response back to the client.
* **Syntax Rules:** Every single-line directive **must** end with a semicolon `;`, and every block uses curly braces `{ }`. Missing a `;` causes `nginx -t` to fail.

---

## 3. Mounting the Config (`-v`) & Common Pitfalls

```bash
docker run -d --name kadavu-proxy --network kadavu-net \
  -p 8080:80 \
  -v $(pwd)/nginx/default.conf:/etc/nginx/conf.d/default.conf:ro \
  nginx:1.27
```

### Anatomy of `-v`
* **Left of `:` (`$(pwd)/nginx/default.conf`)**: The file path on your Ubuntu machine (`$(pwd)` expands to your current working directory).
* **Middle (`/etc/nginx/conf.d/default.conf`)**: The exact path *inside* the Nginx container where Nginx loads site configs. Mounting your file here **replaces** Nginx's built-in `"Welcome to nginx!"` config.
* **Right of `:` (`:ro`)**: **Read-only** mode—Nginx inside the container can read your config, but cannot modify or delete it.

### Two Real Pitfalls We Hit (and How to Avoid Them)
1. **Running `$(pwd)` from the wrong directory (`~/kadavu/nginx` instead of `~/kadavu`):**
   * Running `-v $(pwd)/nginx/default.conf:...` while already inside `~/kadavu/nginx` makes Docker look for `~/kadavu/nginx/nginx/default.conf`. When that file doesn't exist, Docker creates an empty root-owned directory there and Nginx falls back to serving `"Welcome to nginx!"`.
   * **Fix:** Always run the `docker run` command from the repo root (`~/kadavu`), and remove any accidental root-owned folder with `sudo rm -rf ...`.
2. **File extension must be `.conf` (not `.config`):**
   * Nginx's main configuration only includes `/etc/nginx/conf.d/*.conf`. A file named `default.config` will be ignored completely.

---

## 4. `docker run` Argument Order & Throwaway Containers

### Is there a priority order for `docker run` flags?
**No.** Flags like `--rm`, `--name`, `--network`, `-d`, `-p`, and `-v` can appear in **any order**, provided they stay in **Zone 1** (before the image name):

```text
docker run   [1. DOCKER FLAGS — ANY ORDER]   [2. IMAGE NAME]      [3. OVERRIDE COMMAND]
             --rm --network kadavu-net       python:3.12-slim     python -c "import urllib.request; ..."
```

### Why We Use a Temporary Python Container (`--rm`)
Because `blue` and `green` have no `-p` ports mapped to your laptop, your Ubuntu terminal is outside `kadavu-net` and cannot curl `http://green:8000/health` directly.
* Running `docker run --rm --network kadavu-net python:3.12-slim python -c "..."` temporarily teleports a container *inside* `kadavu-net` to check `green:8000/health` privately, prints the result, and self-destructs (`--rm`).
* **Syntax Watchouts:**
  * Only use a trailing `\` when splitting a command onto the **next line** (`\ ` followed by text on the same line escapes the space and causes `exec: " python": executable file not found`).
  * In `python -c "..."`, separate statements on one line with **semicolons `;`**, not colons `:` (`import urllib.request; print(...)`).

---

## 5. Why You Must Test `green` *Before* Reloading Nginx (Exercise C vs. Exercise E)

1. **Why we don't use Nginx to test a new release:**
   * Nginx is the live highway serving real users (`localhost:8080`). If you edit `default.conf` to point at `green` and run `nginx -s reload` *before* checking `/health`, live users are immediately routed into the unverified container.
2. **Why `curl localhost:8080/` still returned `{"version":"3.0"}` on broken `sample-app:3.0`:**
   * In `sample-app:3.0`, `GET /` still works and returns `{"version": "3.0"}` (`200 OK`), while **`GET /health`** is the broken route returning **`HTTP 500 Internal Server Error`**.
   * A blind switch without checking `/health` exposes live users to a broken service even though `/` looks fine!
3. **The Safe Blue-Green Workflow (What Kadavu Automates):**
   * Start `green` (`sample-app:3.0`) inside `kadavu-net` while Nginx keeps serving `blue` (`1.0`).
   * Probe `http://green:8000/health` privately from inside `kadavu-net`.
   * **If `/health` returns `500`:** Never edit `default.conf` and never reload Nginx. Simply remove `green` (`docker rm -f green`). Live users stay on `blue` with zero impact.
   * **If `/health` returns `200`:** Edit `default.conf` (`blue` → `green`), run `docker exec kadavu-proxy nginx -t` to validate syntax and DNS, run `docker exec kadavu-proxy nginx -s reload` for a zero-downtime switch, and finally stop the idle `blue` container.
