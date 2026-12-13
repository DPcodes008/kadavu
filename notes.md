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
# Kadavu: Stage 0 and Stage 1 Notes (Q&A)

Project: Docker deployment manager with blue-green deploys and auto-rollback.
Rule I follow: do it by hand first, then automate it, then explain it.

---

## Part A: Foundations (Stage 0 recap)

### A1. What problem does Kadavu solve?

Shipping a new version of an app to a server is risky. If the new version is broken and it replaces the old one in place, every user sees the breakage immediately.

Kadavu deploys the new version next to the old one, tests it, and only sends users to it once it proves healthy. If it fails, users never left the old version. If it passes and later goes bad, Kadavu switches users back automatically.

**Why it matters:** this is the one-paragraph pitch for the project. Practise saying it in 30 seconds.

### A2. What is Docker?

Docker packages an app together with everything it needs to run (language runtime, libraries, config) so it behaves the same on my laptop, a friend's laptop, and a server. It removes the "works on my machine" problem.

Technically Docker has two parts: the **daemon** (a background service that does the real work) and the **CLI** (the `docker` command, which is just a client that talks to the daemon).

### A3. Image vs container

- **Image:** a frozen, read-only package. Code plus runtime plus libraries. It does nothing by itself.
- **Container:** a running instance of an image. One image can produce many containers, each isolated from the others.

Analogy: an image is to a container what a program file is to a running process.

Images are built in layers (one per Dockerfile instruction), which is why rebuilds are fast when only the last layer changed.

### A4. Registry and tag

- **Registry:** a server that stores images (Docker Hub is the default). `docker pull` downloads from one.
- **Tag:** a label for a version of an image, like `sample-app:2.0`.

**Gotcha:** a tag is a movable label, not a guarantee. `latest` just means "whatever was last pushed without another tag". If a deploy tool uses `latest`, two deploys of "the same thing" can run different code, and rollback becomes meaningless. Kadavu should always deploy explicit tags.

### A5. What does `-p 8001:8000` mean?

`-p HOST_PORT:CONTAINER_PORT`. The left number is the port on my machine, the right number is the port the app listens on inside the container. Traffic to `localhost:8001` is forwarded to port 8000 in the container.

### A6. Why must the app listen on `0.0.0.0` inside a container?

`127.0.0.1` means "only this network namespace". Inside a container, that is the container itself, so only processes inside that container could reach the app. Port forwarding and other containers arrive from outside the namespace, so they would be refused. `0.0.0.0` means "listen on all interfaces".

### A7. What happens to data when a container is removed?

The container's writable layer is deleted with it. Anything the app wrote inside the container is gone. Data that must survive needs a **volume** (storage managed outside the container's life). For Kadavu's sample apps this doesn't matter, but for registered apps with databases it does.

### A8. `docker stop` vs `docker kill` vs `docker rm`

- `stop`: sends SIGTERM so the app can shut down gracefully, waits (10 seconds by default), then sends SIGKILL.
- `kill`: sends SIGKILL immediately by default.
- `rm`: deletes a stopped container (and its writable layer). `rm -f` stops and deletes.

**Why it matters:** when Kadavu retires the old version, it should `stop` (graceful) so in-flight requests finish, not `kill`.

### A9. How does the `docker` CLI actually work?

The CLI sends HTTP requests to the daemon's REST API over a Unix socket (`/var/run/docker.sock`). `docker ps` is roughly `GET /containers/json`. Kadavu is another client of this same API, through the `docker-py` library.

---

## Part B: Stage 1 (Reverse proxy and manual blue-green)

### B1. What is a reverse proxy?

A server that sits in front of one or more app servers. Clients talk only to the proxy. The proxy forwards each request to a backend and returns the response. The client never learns which backend answered.

Receptionist analogy: visitors only know the receptionist. Who actually handles the request behind the desk can change without the visitor noticing.

(A *forward* proxy is the opposite: it sits in front of clients and hides them from servers, like a VPN or school proxy.)

### B2. Why does the user's address never change during a deploy?

The user's address is the proxy's address (here `localhost:8080`). The apps behind it have no public address at all. Switching versions only changes where the proxy forwards to, which is internal. So nothing the user knows or bookmarked changes.

### B3. What is Nginx and what does its config say?

Nginx is a web server that is very commonly used as a reverse proxy. Our config is tiny:

- `server { listen 80; ... }` says "accept requests on port 80".
- `location / { proxy_pass http://blue:8000; }` says "send everything to the container named blue on port 8000".

Switching versions means changing `blue` to `green` in that one line and reloading.

### B4. Why can Nginx reach `blue` by name?

On a **user-defined** Docker network (like `kadavu-net`), Docker runs an embedded DNS server (visible inside containers at `127.0.0.11`). It resolves container names to their current IPs. So `blue` becomes something like `172.18.0.2` automatically.

**Gotchas:**
- This does **not** work on the default `bridge` network. You must create your own network.
- The name is the container name, so Kadavu must name containers predictably (for example `appname-blue`, `appname-green`).

### B5. Why don't the app containers publish a host port?

Only the proxy needs to be reachable from outside. Apps on `kadavu-net` are reachable by other containers on that network but not from the internet or my host. That is:
1. Safer, because users can't bypass the proxy and hit an unchecked version directly.
2. Simpler, because blue and green can both listen on 8000 with no port conflicts (each container has its own network namespace).

### B6. What exactly happens during `nginx -s reload`?

1. I edit the config file. Nginx still runs the old config from memory, so nothing changes yet.
2. `nginx -s reload` sends the **master process** a signal (SIGHUP).
3. The master reads and **validates** the new config. If invalid, it logs an error and keeps running the old config.
4. If valid, it starts **new worker processes** with the new config.
5. It tells the **old workers** to stop accepting new connections, finish their in-flight requests, and then exit.

For a moment both generations exist. New requests go to new workers, old requests finish on old workers. Nothing is dropped, so it is zero downtime.

### B7. Reload vs restart

A restart stops Nginx completely and starts it again, so there is a gap where nothing answers and in-flight requests are cut off. A reload never has that gap. Kadavu must always reload, never restart.

**Caveat:** very long-lived connections (WebSockets, streaming) stay on the old worker until the client closes them. That is expected behaviour, and there is a `worker_shutdown_timeout` setting to cap it.

### B8. Why run `nginx -t` before reloading?

`nginx -t` checks the config for syntax and resolvable-reference errors without applying it. It gives Kadavu a clear yes/no before it commits anything.

In code the rule is: **validate first, reload only on success, and only record "switched" in the database after the reload succeeds.** Otherwise the database could claim green is live while Nginx still serves blue, and the system's picture of reality is wrong.

(Even without `-t`, a bad reload keeps the old workers running. But a plain `reload` command returns before you know whether it worked cleanly, so `-t` gives a clean, scriptable answer first.)

### B9. There are two "tests" in Kadavu. What is the difference?

| | Health check | `nginx -t` |
|---|---|---|
| Asks | Does the new app work? | Is the proxy config valid? |
| Target | The new container's `/health` endpoint | The Nginx config file |
| Failure means | Bad app version, do not switch | Bad config, do not reload |
| Typical cause | Bug in v3, slow startup | Typo, referencing a container that doesn't exist |

A deploy can pass one and fail the other. Always say which one you mean.

### B10. In a failed deploy, which step never happens, and why is rollback almost free?

The **traffic switch** (config edit plus reload) never happens, because the health check failed first. Users were on blue the whole time and blue was never touched. So there is nothing to undo, only cleanup: stop and remove green and record the failure.

In a normal in-place deploy, the old version is stopped before or while the new one starts. If the new one is broken, users are already hit by errors and recovery means urgently bringing the old version back. Blue-green moves the risk off to the side, where users cannot see it.

### B11. Why keep the old version running briefly after a successful switch?

It gives instant rollback. If the new version starts failing a minute after the switch, Kadavu just points Nginx back at the old container and reloads. No pull, no start-up wait. Once the new version has been stable for a while, the old one is stopped and removed to free resources.

This is the basis of **post-switch monitoring**, which is what makes "automatic rollback" real rather than just "failed to start".

### B12. What does "blue" and "green" actually mean?

Nothing magical. They are just two slots. At any time one is live and the other is idle. After a successful deploy the idle one becomes live and the live one becomes the standby. Next deploy goes into whichever slot is currently idle. Kadavu must track which colour is live per application.

### B13. How does blue-green compare to other deployment strategies?

- **Recreate (in-place):** stop old, start new. Simple, but has downtime and risky rollback.
- **Rolling:** replace instances one at a time. Needs several instances of the app. No full second copy, but a mixed-version period.
- **Blue-green (Kadavu):** full second copy, atomic switch. Costs double resources briefly.
- **Canary (brownie):** send a small percentage of traffic to the new version first, increase gradually.

### B14. Gotcha: Nginx resolves container names when it loads config

If the config says `proxy_pass http://green:8000;` and no container named `green` exists, `nginx -t` fails with "host not found in upstream". Consequence: **the new container must be running before the config is validated and reloaded.** Kadavu's order is: start container, health check, then edit config, validate, reload.

Related subtlety: Nginx looks up the IP once at load time. If a container is replaced and gets a new IP, Nginx keeps the stale IP until the next reload. In Kadavu this is fine because every switch includes a reload.

### B15. Gotcha: single-file bind mounts and editors

With `-v ./default.conf:/etc/nginx/conf.d/default.conf`, some tools (`sed -i`, many editors) save by writing a **new file** and replacing the old one. The container keeps pointing at the old file's inode and never sees the change.

Fix for Kadavu: mount the **directory** (`-v ./nginx/conf.d:/etc/nginx/conf.d`) so replaced files are still picked up, and have Kadavu write the new config via a temp file then rename (atomic replace).

### B16. Why should the config swap be atomic?

If Kadavu writes `default.conf` in place and crashes mid-write, Nginx could be left with a half-written config. Safer: write to `default.conf.new`, test it, then rename it over the real file in one step. Better still, keep the previous good config around so a failed test never touches the live one.

### B17. What if the reload succeeds but the database write fails (or Kadavu crashes between the two)?

Reality and records disagree. Nginx is serving green, but the database still says blue is live. This is why Kadavu needs **startup reconciliation**: on boot it inspects what is actually running (containers, current Nginx upstream) and fixes its records to match reality. The real world is the source of truth, not the database.

### B18. Why is `latest` risky, and what should Kadavu do instead?

It is not a fixed version. Deploying `latest` twice can run different code, and "roll back to the previous deployment" would reference the same tag that has already changed. Kadavu stores the explicit tag (and ideally the image digest, which is immutable) for every deployment so rollback targets an exact artifact.

### B19. Why must the health check require several consecutive successes?

A single 200 can be a fluke (app started, then crashed, or a lucky early response). Requiring N consecutive successes within a timeout, after a startup grace period, avoids both false passes and false failures from slow boots.

---

## Part C: Stage 1 hands-on checklist

- [ ] Created `kadavu-net` and ran blue (1.0) and green (2.0) with no published ports
- [ ] Reached `blue` and `green` by name from a throwaway container
- [ ] Wrote `nginx/default.conf` with `proxy_pass` to blue
- [ ] Ran Nginx on `kadavu-net` with the config mounted, `curl localhost:8080` returned 1.0
- [ ] Switched to green with `nginx -t` then reload, curl loop showed no gaps
- [ ] Broke the config on purpose, read the `nginx -t` error
- [ ] Simulated a failed deploy with v3: did not switch, removed green

---

## Part D: Self-test (answer without looking, then check)

1. Why does a client's view of the system not change when we switch from blue to green?
2. What are the five things that happen during an Nginx reload?
3. Why can containers find each other by name, and when does that not work?
4. What is the difference between the health check and `nginx -t`?
5. In what order must Kadavu do: start container, health check, edit config, `nginx -t`, reload, update database? Why that order?
6. Why is a failed blue-green deploy cheaper to recover from than a failed in-place deploy?
7. What breaks if the Kadavu process crashes right after the reload but before the database update? How is it fixed?
8. Why mount the config directory instead of a single file?
9. Why keep the old container alive for a while after switching?
10. Why should Kadavu deploy explicit tags and not `latest`?
11. Why `docker stop` instead of `docker kill` when retiring the old version?
12. Compare blue-green with rolling and canary deployments in two sentences each.

# Python Core Concepts: Functions vs. Methods & Objects vs. Variables

---

## 1. Functions vs. Methods

In Python, both **functions** and **methods** are reusable blocks of code designed to perform specific tasks, accept inputs (arguments), and return outputs. However, they differ in how they are defined, stored, and called.

### Key Differences

| Feature | Function | Method |
| :--- | :--- | :--- |
| **Association** | Standalone; does not belong to any object or class. | Associated with a specific class or object. |
| **Syntax to Call** | `function_name(argument)` | `object.method_name(argument)` |
| **Data Access** | Operates only on the data explicitly passed to it. | Implicitly receives the object (`self`) it was called on and can access/modify its internal state. |
| **Definition** | Defined using `def` at the module (top) level or inside another function. | Defined using `def` inside a `class` block. |

---

### Deep Dive: Functions

A function exists independently. You pass data into it, it processes that data, and it returns a result.

```python
# Built-in standalone function
numbers = [10, 20, 30]
count = len(numbers)  # Output: 3

# Custom standalone function
def greet(name):
    return f"Hello, {name}!"

print(greet("Alice"))  # Output: Hello, Alice!
```

---

### Deep Dive: Methods

A method is essentially a function that lives inside a class. When called on an object (an instance of that class), Python automatically passes that object as the first argument (conventionally named `self`).

```python
# Built-in string method
text = "python"
upper_text = text.upper()  # Called ON the string object 'text'
print(upper_text)          # Output: PYTHON

# Built-in list method (modifies the object in place)
fruits = ["apple", "banana"]
fruits.append("cherry")    # Called ON the list object 'fruits'
print(fruits)              # Output: ['apple', 'banana', 'cherry']
```

### Custom Class Example (Bringing Functions & Methods Together)

```python
class Dog:
    def __init__(self, name):
        self.name = name  # Attribute stored on the object

    # This is a METHOD because it belongs to the Dog class
    def bark(self):
        return f"{self.name} says Woof!"

# Creating a Dog object
my_dog = Dog("Buddy")

# Calling a METHOD on the object
print(my_dog.bark())  # Output: Buddy says Woof!

# Calling a standalone FUNCTION on the object's attribute
print(len(my_dog.name))  # Output: 5
```

> **Under the Hood:** In Python, a method is technically just a function stored as an attribute of a class. When accessed through an instance (`my_dog.bark`), Python binds the instance (`my_dog`) to the function's `self` parameter, turning it into a *bound method*.

---

## 2. Objects vs. Variables

A common point of confusion for beginners coming from languages like C or Java is thinking of variables as "boxes" that hold data. **In Python, variables are not boxes; they are labels (references) attached to objects.**

### Key Differences

| Feature | Object | Variable |
| :--- | :--- | :--- |
| **What it is** | The actual chunk of data stored in computer memory. | A human-readable name (pointer/reference) linked to an object. |
| **Properties** | Has a **type** (e.g., `int`, `list`), a **value**, and a unique **identity** (memory address). | Has no type of its own—it simply adopts the type of whatever object it points to. |
| **Lifecycle** | Created in memory when instantiated; destroyed by Garbage Collection when no variables point to it. | Created when assigned (`=`); can be reassigned to point to a completely different object at any time. |

---

### The Sticky Note Analogy

* **Object:** The physical item sitting in a warehouse (computer memory).
* **Variable:** A sticky note with a name written on it, stuck onto that item so you can find it.

```python
a = [1, 2, 3]
b = a
```

1. Python creates **one list object** `[1, 2, 3]` in memory.
2. It attaches the sticky note `a` to that list.
3. `b = a` does **not** copy the list. It simply puts a second sticky note `b` onto the **exact same list object**.

You can verify they point to the exact same object using Python's built-in `id()` function or the `is` operator:

```python
print(id(a) == id(b))  # Output: True
print(a is b)          # Output: True
```

---

### Mutability & Reassignment: Practical Implications

Understanding the difference between objects and variables prevents common bugs, especially with **mutable** objects (like lists and dictionaries) versus **immutable** objects (like integers and strings).

#### Case A: Mutating an Object (Affects all variables pointing to it)
```python
list_1 = [10, 20]
list_2 = list_1       # Both point to the SAME list object

list_2.append(30)     # Mutates the underlying object

print(list_1)         # Output: [10, 20, 30] (list_1 sees the change!)
```

#### Case B: Reassigning a Variable (Moves the sticky note)
```python
x = 5                 # 'x' points to integer object 5
y = x                 # 'y' also points to integer object 5

x = 10                # 'x' sticky note is moved to a NEW integer object 10

print(x)              # Output: 10
print(y)              # Output: 5 (y still points to 5)
```

---

## Summary Cheat Sheet

* **Function:** Independent reusable code (`len(x)`).
* **Method:** Function tied to an object (`x.append(1)`).
* **Object:** The real data in memory with a type, value, and ID (`[1, 2, 3]`).
* **Variable:** Just a name tag pointing to an object (`my_list`).
# Python & OOP Learning Notes
## Kadavu — Stage 2: Docker SDK with Python

These notes document our learning journey, starting from Python OOP fundamentals and progressing towards controlling Docker through Python.

The objective is not just to learn syntax. It is to understand what happens internally when we write code.

---

# 1. Python Fundamentals — Prerequisites

We already understand the following Python concepts:

- Variables and data types
- Lists and dictionaries
- Functions
- Loops
- Conditional statements (`if`, `else`, `elif`)

We are building OOP on top of these concepts.

# 2. Object-Oriented Programming (OOP)

## 2.1 Why OOP?

Imagine managing 1,000 students.

Each student has:
- A name
- Marks
- An attendance record

Each student also has operations:
- Update marks
- Calculate attendance
- Display details

Without OOP, we might maintain separate dictionaries and functions.

OOP gives us a way to bundle related data and behaviour into reusable structures.

## 2.2 Classes

A **class is a blueprint for creating objects.**

Example:

```python
class Car:
    pass
```

This defines a class called `Car`.

It does not create a car object yet.

## 2.3 Objects

An **object is an instance of a class.**

```python
class Car:
    pass

car1 = Car()
car2 = Car()
```

Here:
- `Car` is the class.
- `car1` is an object.
- `car2` is another object.

Both objects are created from the same class, but they are independent instances.

## 2.4 Attributes

Attributes are variables associated with an object.

```python
class Car:
    def __init__(self, brand):
        self.brand = brand
        self.speed = 0

car1 = Car("Toyota")

print(car1.brand)
print(car1.speed)
```

Output:

```text
Toyota
0
```

Here:
- `brand` is an attribute.
- `speed` is an attribute.
- `self.brand` stores the brand in that particular object.

Different objects can have different attribute values.

```python
car1 = Car("Toyota")
car2 = Car("Honda")

print(car1.brand)  # Toyota
print(car2.brand)  # Honda
```

## 2.5 The `__init__()` method

`__init__()` is a special method that Python automatically calls when a new object is created.

```python
class Student:
    def __init__(self, name):
        self.name = name
        self.marks = 0

s1 = Student("Midhun")
```

When `Student("Midhun")` executes:

1. Python creates a new Student object.
2. Python calls its `__init__()` method.
3. `"Midhun"` is passed as the `name` argument.
4. `self.name` is assigned `"Midhun"`.
5. `self.marks` is assigned `0`.

The object is now initialised.

## 2.6 Understanding `self`

`self` refers to the particular object on which a method is operating.

```python
class Car:
    def __init__(self, brand):
        self.brand = brand

    def accelerate(self):
        print(self.brand, "is accelerating")
```

Usage:

```python
car1 = Car("Toyota")
car2 = Car("Honda")

car1.accelerate()
car2.accelerate()
```

Output:

```text
Toyota is accelerating
Honda is accelerating
```

When we call:

```python
car1.accelerate()
```

Python effectively passes `car1` as the first argument:

```python
Car.accelerate(car1)
```

This explains why the method receives `self`.

## 2.7 Methods

A method is a function defined inside a class.

```python
class Car:
    def accelerate(self):
        print("Accelerating")

car = Car()
car.accelerate()
```

Difference:

- Function: Defined independently.
- Method: Defined inside a class and associated with its objects or class.

## 2.8 Attributes versus Methods

| Attributes | Methods |
|---|---|
| Store data | Perform operations |
| Usually variables | Functions defined in a class |
| `car.brand` | `car.accelerate()` |

---

# 3. The Four Pillars of OOP

## 3.1 Encapsulation

**Definition:** Bundling data and related methods together while controlling access to the object's internal state.

Example:

```python
class BankAccount:
    def __init__(self, balance):
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if amount <= self.balance:
            self.balance -= amount
        else:
            print("Insufficient balance")
```

Usage:

```python
account = BankAccount(1000)

account.deposit(500)
account.withdraw(200)
```

The account object contains:
- Data: `balance`
- Methods: `deposit()` and `withdraw()`

### Why is this useful?

Without a controlled interface, different parts of a program could modify an account's balance incorrectly.

For example:

```python
account.balance = -999999
```

Python allows this because `balance` is public.

The withdrawal method provides a controlled way of modifying the balance, but it does not prevent direct assignment.

Python provides mechanisms such as:
- Naming conventions (`_balance`)
- Name mangling (`__balance`)
- Properties (`@property`)

These help implement stronger access control.

### Important distinction

Encapsulation is NOT simply using `if-else`.

- `if-else` performs conditional execution.
- Encapsulation organises data and related behaviour and helps control access to that data.

Validation rules can be implemented inside encapsulated methods.

**Remember:** Encapsulation = Bundling + Controlled access.

## 3.2 Abstraction

**Definition:** Hiding unnecessary implementation details and exposing a simpler interface to the user.

Analogy: Driving a car.

We use:
- Steering wheel
- Accelerator
- Brake

We don't need to understand the entire engine mechanism to drive.

Python example:

```python
class CoffeeMachine:

    def make_coffee(self):
        self.boil_water()
        self.grind_beans()
        self.brew()

        print("Coffee is ready!")

    def boil_water(self):
        print("Boiling water...")

    def grind_beans(self):
        print("Grinding beans...")

    def brew(self):
        print("Brewing coffee...")
```

Usage:

```python
machine = CoffeeMachine()
machine.make_coffee()
```

The user only needs to call `make_coffee()`.

The internal steps are handled by the object.

### Encapsulation versus Abstraction

| Encapsulation | Abstraction |
|---|---|
| Bundles data and methods | Hides implementation complexity |
| Helps control access to state | Exposes a simpler interface |
| Focuses on organisation and protection | Focuses on simplifying usage |

**Remember:** Abstraction = Hide complexity, expose simplicity.

## 3.3 Inheritance

**Definition:** A class can acquire attributes and methods from another class.

Example:

```python
class Vehicle:
    def __init__(self, brand, speed):
        self.brand = brand
        self.speed = speed

    def accelerate(self):
        print("Vehicle accelerating")

    def brake(self):
        print("Vehicle braking")
```

Now create child classes:

```python
class Car(Vehicle):
    pass

class Bike(Vehicle):
    pass
```

Here:
- `Vehicle` = Parent class / Superclass
- `Car` = Child class / Subclass
- `Bike` = Child class / Subclass

Usage:

```python
car = Car("Toyota", 120)
bike = Bike("Yamaha", 80)

car.accelerate()
bike.brake()
```

Both objects can use the methods inherited from `Vehicle`.

### Adding specialised functionality

```python
class Car(Vehicle):
    def open_boot(self):
        print("Boot opened")

class Bike(Vehicle):
    def wheelie(self):
        print("Doing a wheelie!")
```

Now:
- Car inherits common vehicle functionality and adds `open_boot()`.
- Bike inherits common vehicle functionality and adds `wheelie()`.

### Why inheritance?

- Code reusability
- Avoids unnecessary duplication
- Allows specialised classes to extend common functionality

**Remember:** Inheritance = Reuse and extend existing functionality.

## 3.4 Polymorphism

**Definition:** The same interface or method call can produce different behaviour depending on the object.

Example:

```python
class Dog:
    def speak(self):
        print("Woof!")

class Cat:
    def speak(self):
        print("Meow!")

class Cow:
    def speak(self):
        print("Moo!")
```

Each class has a method named `speak()`, but the behaviour differs.

```python
dog = Dog()
cat = Cat()
cow = Cow()

dog.speak()
cat.speak()
cow.speak()
```

Output:

```text
Woof!
Meow!
Moo!
```

### Polymorphism through a common function

```python
def make_it_speak(animal):
    animal.speak()
```

Usage:

```python
make_it_speak(dog)
make_it_speak(cat)
make_it_speak(cow)
```

The function remains the same, but the result depends on the object passed to it.

This is an example of duck typing in Python.

**Remember:** Polymorphism = Same interface, different behaviour.

## 3.5 Four Pillars — Quick Revision

| Pillar | Core idea |
|---|---|
| Encapsulation | Bundle data and related methods; control access |
| Abstraction | Hide unnecessary implementation details |
| Inheritance | Reuse functionality from another class |
| Polymorphism | Same interface, different behaviours |

---

# 4. Understanding Nested Object Access

This is particularly important for understanding the Docker SDK.

Consider:

```python
class Wheels:
    def rotate(self):
        print("Wheels rotating")


class Car:
    def __init__(self):
        self.wheels = Wheels()


my_car = Car()
```

When `my_car` is created:

1. Python creates a Car object.
2. `__init__()` executes.
3. `Wheels()` creates a Wheels object.
4. That object is stored in `self.wheels`.

Therefore:

```python
my_car.wheels
```

returns the Wheels object.

And:

```python
my_car.wheels.rotate()
```

calls the `rotate()` method belonging to that Wheels object.

### Breaking down the expression

| Expression | Meaning |
|---|---|
| `my_car` | Car object |
| `my_car.wheels` | Wheels object stored inside the Car object |
| `my_car.wheels.rotate()` | Calls the Wheels object's method |

### Important insight

An object can hold references to other objects through its attributes.

This allows us to build complex systems from smaller objects.

This is called object composition.

---

# 5. Introducing the Docker SDK for Python

## 5.1 Why Docker SDK?

Previously, we controlled Docker through terminal commands:

```bash
docker ps
docker images
docker stop my-container
docker rm my-container
```

But Kadavu needs to perform Docker operations programmatically.

We could execute terminal commands through Python's `subprocess` module.

However, the Docker SDK provides a more convenient Python interface to the Docker Engine API.

Package:

`docker`

Import:

```python
import docker
```

## 5.2 Installing the package

```bash
pip install docker
```

The package is commonly called `docker` or `docker-py`.

We import it using:

```python
import docker
```

## 5.3 Creating a Docker Client

```python
import docker

client = docker.from_env()
```

Understanding this:

- `docker` = Imported Python module.
- `from_env()` = Function that creates a Docker client using environment-based Docker connection settings.
- `client` = Variable holding the returned DockerClient object.

We can inspect its type:

```python
print(type(client))
```

Expected output resembles:

```text
<class 'docker.client.DockerClient'>
```

This confirms that `client` is a DockerClient object.

## 5.4 Understanding `client.containers.list()`

This is one of the most important expressions in our project.

```python
client.containers.list()
```

Let's break it down.

### First: `client`

```python
client
```

This is our DockerClient object.

It is the main interface through which we interact with Docker.

### Second: `client.containers`

```python
client.containers
```

The DockerClient object exposes an attribute named `containers`.

This gives us a container-management object, specifically a `ContainerCollection` object in the Docker SDK.

It provides methods for managing containers.

### Third: `client.containers.list()`

```python
client.containers.list()
```

`list()` is a method belonging to the container collection object.

It retrieves containers from Docker and returns a Python list of container objects.

### Complete breakdown

| Expression | What it represents |
|---|---|
| `client` | DockerClient object |
| `client.containers` | ContainerCollection object |
| `client.containers.list()` | Method call that returns a list of container objects |

### Visual representation

```text
client
  |
  |-- DockerClient object
          |
          |-- containers
                  |
                  |-- ContainerCollection object
                          |
                          |-- list()
                          |-- run()
                          |-- get()
```

The important idea:

This is NOT three functions nested inside one another.

It is a chain of object attribute access followed by a method call.

---

# 6. Our First Docker SDK Program

```python
import docker

client = docker.from_env()

containers = client.containers.list()

print(containers)
```

What happens?

1. Import the Docker SDK.
2. Create a DockerClient object.
3. Access its `containers` attribute.
4. Call the `list()` method.
5. Store the returned Python list in `containers`.
6. Print the result.

Note: `client.containers.list()` lists running containers by default. To include stopped containers, use:

```python
containers = client.containers.list(all=True)
```

## 6.1 What does `containers` contain?

It contains a Python list of Docker container objects.

For example:

```python
containers = client.containers.list()

for container in containers:
    print(container.name)
```

Each `container` in the loop represents a Docker container object.

We can inspect its attributes:

```python
for container in containers:
    print(container.id)
    print(container.name)
    print(container.status)
```

These are attributes of the individual container objects.

---

# 7. Current Learning Status

Completed:

- [x] Python classes and objects
- [x] Attributes and methods
- [x] `__init__()`
- [x] Understanding `self`
- [x] Encapsulation
- [x] Abstraction
- [x] Inheritance
- [x] Polymorphism
- [x] Nested object access
- [x] Docker SDK installation concept
- [x] Creating a Docker client using `docker.from_env()`
- [x] Understanding `client.containers.list()` structurally

Next topics:

- [ ] Execute the first Docker SDK program on Ubuntu.
- [ ] Inspect returned container objects.
- [ ] Understand container attributes and methods.
- [ ] List Docker images through Python.
- [ ] Create and run containers through Python.
- [ ] Stop and remove containers through Python.
- [ ] Learn Docker SDK error handling.
- [ ] Build Kadavu's deployment operations using the SDK.

---

# 8. Our Learning Philosophy

The objective is to understand every part of Kadavu rather than blindly copy code.

For every new concept:

1. Understand the problem it solves.
2. Build a small example from scratch.
3. Understand every line.
4. Predict what the code will do.
5. Execute it and inspect the output.
6. Only then use it in Kadavu.

**Our end goal:** Build a proper Docker deployment manager in Python, with a complete understanding of the architecture and implementation.
# Python OOP: Object Composition & The Docker SDK Architecture

## 1. Object Composition ("Has-A" Relationship)
**Object Composition** is an Object-Oriented Programming (OOP) design pattern where one class contains an instance of another class inside its attributes. Instead of putting all code into one giant class, you break features into smaller, specialized classes and connect them.

### Basic Example (`Bike` and `Engine`)
```python
class Engine:
    def __init__(self):
        print("ENgine")
        self.model = "2stroke"

class Bike:
    def __init__(self):
        # Composition: A Bike "has-an" Engine
        self.engine = Engine()

# Execution
my_bike = Bike()
print(my_bike.engine.model)
```

### Step-by-Step Execution Flow
1. **`my_bike = Bike()`** calls `Bike.__init__()`.
2. Inside `Bike.__init__()`, **`Engine()`** runs, which automatically triggers `Engine.__init__()`.
3. `Engine.__init__()` executes `print("ENgine")` and attaches `self.model = "2stroke"` to the new `Engine` object.
4. That initialized `Engine` object is saved inside `my_bike.engine`.
5. **`my_bike.engine.model`** uses **dot-notation chaining** to step from `my_bike` → into its `engine` object → and retrieve the `"2stroke"` string.

**Console Output:**
```text
ENgine
2stroke
```

---

## 2. Class Name vs. Attribute Name
In Python, **a class's name does not have to match the attribute name** it gets assigned to.

* **Class Name:** The name of the blueprint (written in `PascalCase`, e.g., `Engine`, `ContainerCollection`).
* **Attribute Name:** The variable attached to an object using `self.` (written in `snake_case`, e.g., `self.engine`, `self.containers`).

```python
class Motor:
    def __init__(self):
        self.model = "2stroke"

class Bike:
    def __init__(self):
        # The class is named 'Motor', but the attribute is named 'engine'
        self.engine = Motor()

my_bike = Bike()
print(my_bike.engine.model)  # Still accessed via '.engine', NOT '.motor'
```

---

## 3. Real-World Example: The Docker Python SDK
The Docker SDK for Python (`docker`) uses this exact composition pattern to organize features like containers, images, volumes, and networks.

### Side-by-Side Architecture Comparison

| Concept | Your Example | Docker Python SDK |
| :--- | :--- | :--- |
| **Main Outer Class** | `Bike` | `DockerClient` |
| **Outer Object Variable** | `my_bike = Bike()` | `client = docker.from_env()` |
| **Inner Helper Class** | `Engine` | `ContainerCollection` |
| **Composition Link** | `self.engine = Engine()` | `self.containers = ContainerCollection(client=self)` |
| **Dot-Notation Chain** | `my_bike.engine.model` | `client.containers.list()` |

### How the Docker SDK Looks Internally
```python
# Defined in docker/models/containers.py
class ContainerCollection:
    def __init__(self, client):
        self.client = client

    def list(self):
        # Logic to fetch containers from the Docker daemon
        ...

# Defined in docker/client.py
class DockerClient:
    def __init__(self):
        # Class name is ContainerCollection, attribute name is 'containers'
        self.containers = ContainerCollection(client=self)
```

### Why Is It Named `ContainerCollection`?
The SDK separates **groups of resources** from **individual resources** using two different classes:
1. **`ContainerCollection` (Plural Manager):** Manages all containers on your system (e.g., `.list()`, `.run()`, `.get()`). Attached to `client.containers` so you can write clean, readable code (`client.containers.list()` instead of `client.container_collection.list()`).
2. **`Container` (Singular Item):** Represents one specific container returned by `.list()` or `.get()` (e.g., `container.stop()`, `container.logs()`).

---

## 4. Instantiating `ContainerCollection` Separately
Just like you can create a standalone `Engine()` without creating a `Bike`, you can import and instantiate `ContainerCollection` directly without going through `client.containers`.

```python
import docker
from docker.models.containers import ContainerCollection

# 1. Create the main client connection to the Docker daemon
client = docker.from_env()

# 2. Instantiate ContainerCollection directly (requires passing 'client')
standalone_containers = ContainerCollection(client=client)

# 3. Call methods directly on your standalone object
print(standalone_containers.list())
```

### Key Takeaway
Unlike `Engine()`, which takes zero arguments, `ContainerCollection(client=client)` **requires a `DockerClient` instance** so it knows how to communicate with the Docker daemon. `DockerClient` attaches `self.containers` automatically to save you from writing that setup code every time.
DP, we're entering **Stage 2: Docker from Python**. This is where Kadavu starts becoming an actual deployment manager rather than a collection of Docker commands you execute manually.

And I want to follow the same approach we used for Stage 0 and Stage 1:

1. Understand the concept from first principles.
2. Understand the underlying mechanism.
3. Learn the Python API and its arguments.
4. Understand every line of code we write.
5. Perform small experiments ourselves.
6. Only then implement the actual module.

**One important rule: I won't dump the complete implementation on you.** You said you want to write the code yourself. I'll teach, help design interfaces, review your code and debug it. You should be the one driving.

I've read your Stage 2 instructions and your existing Kadavu notes. We'll follow that plan, including the six functions and the five design decisions.

# **Stage 2 — Docker from Python**

Stage 2

Learning mode

1–2 days

## **Module breakdown**

| Module | Topic                                         |
| ------ | --------------------------------------------- |
| 1      | Docker architecture recap and Docker SDK      |
| 2      | Docker client and daemon connection           |
| 3      | Images and image management                   |
| 4      | Containers and their lifecycle through Python |
| 5      | Container inspection and attributes           |
| 6      | Executing commands inside containers          |
| 7      | Logs and streaming                            |
| 8      | Docker exceptions and error handling          |
| 9      | Designing Kadavu's Docker interface           |

We'll learn each module before moving to the next. No rushing.

# **Module 1 — Docker architecture and docker-py**

## **1. First, remember what we built**

In Stage 0, you learned that Docker has two major components.

**Your Python application**

Kadavu — our deployment manager

HTTP requests over Unix socket

**Docker daemon (**`dockerd`**)**

Background service that manages Docker resources

**Containers**

Create, start, stop, inspect

**Images**

Pull, list, build

Remember this command from your notes?

```
curl --unix-socket /var/run/docker.sock \
  http://localhost/containers/json
```

You were directly talking to the Docker daemon through its REST API.

Now consider:

```
docker ps
```

Who executes this command?

Not Docker itself magically interpreting your terminal.

The `docker` CLI is a client. It sends a request to the daemon, receives the response, and displays it in a human-readable format.

**This is the central concept of Stage 2.**

We are replacing the Docker CLI with a Python client.

## **2. What exactly is docker-py?**

Official package name: docker · Common library name: docker-py

Docker provides a Python SDK that allows Python programs to interact with the Docker Engine API.

For example:

| Terminal command      | Python equivalent                          |
| --------------------- | ------------------------------------------ |
| `docker ps`           | `client.containers.list()`                 |
| `docker images`       | `client.images.list()`                     |
| `docker pull nginx`   | `client.images.pull("nginx")`              |
| `docker stop blue`    | `container.stop()`                         |
| `docker logs blue`    | `container.logs()`                         |
| `docker inspect blue` | `container.attrs` after inspection/refresh |

Notice something?

We're not executing terminal commands from Python.

We're using Python objects and methods to communicate with Docker.

That distinction is important.

### **Why not just use Python's subprocess?**

You might wonder:

Why not do this?

```
import subprocesssubprocess.run(["docker", "ps"])
```

That works, but it is not what we want.

There are two approaches:

**Approach A — subprocess**

Python → Docker CLI → Docker daemon

**Approach B — docker-py**

Python → Docker SDK → Docker daemon

We prefer B because:

- We get structured Python objects instead of parsing terminal output.
- We get proper exceptions.
- We can directly manipulate containers, images and networks.
- We can stream logs.
- We avoid depending on the CLI's text output format.

For a deployment manager, structured programmatic access is much cleaner.

## **3. Installing the SDK**

Inside your Kadavu virtual environment:

```
pip install docker
```

Let's understand every part.

- `pip`: Python package installer.
- `install`: Tells pip to install a package.
- `docker`: The package name on PyPI.

Important distinction:

```
pip install docker
```

The package is named `docker`, but in Python we import it using:

```
import docker
```

Not `import docker_py`.

## **4. Your first Docker Python program**

Create `kadavu/scratch.py`.

For now, we only want to establish a connection.

```
import dockerclient = docker.from_env()print(client.version())
```

Let's understand this line by line.

**Line 1**

```
import docker
```

Imports the Docker Python SDK.

This gives us access to the classes, functions and modules provided by the package.

**Line 2**

```
client = docker.from_env()
```

This is important.

`from_env()` creates a Docker client using the connection settings available in your environment.

On your Ubuntu machine, it will typically discover the Docker Unix socket:

```
unix:///var/run/docker.sock
```

Think of `client` as our remote control for Docker.

Through it, we can access:

```
client.containersclient.imagesclient.networks
```

We'll explore each of these.

**Line 3**

```
print(client.version())
```

Asks the Docker daemon for its version information.

It returns a Python dictionary containing information such as:

- Docker Engine version
- API version
- Operating system
- Architecture
- Go version

This is equivalent to checking Docker's version from your terminal:

```
docker version
```

One small distinction: `docker version` can display both client and server information, whereas `client.version()` asks the daemon for its version.

## **5. The Docker client object**

Let's understand what `client` actually represents.

Imagine:

```
client = docker.from_env()
```

We have created a high-level Docker client.

It exposes different resource managers.

**client**

DockerClient object

**images**

Image management

**containers**

Container management

**networks**

Network management

For example:

```
client.containers.list()
```

Means:

1. Access the container manager.
2. Call its `list()` method.
3. Ask Docker for the containers.
4. Receive Python container objects.

Similarly:

```
client.images.list()
```

Lists Docker images.

And:

```
client.networks.list()
```

Lists Docker networks.

The naming is quite intuitive once you understand the object structure.

# **Module 2 — Connecting to Docker and exploring resources**

Now let's move beyond creating the client.

## **1. Understanding&#x20;**`from_env()`

```
client = docker.from_env()
```

The `from_env()` method looks for Docker connection configuration in environment variables.

Some important ones:

| Variable            | Purpose                                      |
| ------------------- | -------------------------------------------- |
| `DOCKER_HOST`       | Specifies where the Docker daemon is running |
| `DOCKER_TLS_VERIFY` | Enables TLS verification                     |
| `DOCKER_CERT_PATH`  | Location of TLS certificates                 |

On your Ubuntu setup, you probably don't need to configure any of these manually.

Docker SDK will generally connect through the default Unix socket.

**What's a Unix socket?**

You already encountered:

```
/var/run/docker.sock
```

A Unix socket is an inter-process communication mechanism. It allows two processes on the same machine to communicate.

Here:

- Your Python process sends requests.
- Docker daemon receives them.
- Docker daemon performs operations.
- The response comes back to Python.

One important security detail: access to the Docker socket effectively grants extensive control over the host. Don't expose it to untrusted applications.

## **2. What does the client return?**

Let's examine:

```
version = client.version()print(type(version))print(version)
```

`type()` is a built-in Python function that tells you the type of an object.

The version method returns a dictionary.

You can access individual values:

```
print(version["Version"])print(version["ApiVersion"])
```

This is useful because we don't have to parse text output.

### **Your first experiment**

Run these commands in your terminal:

```
docker version
```

Then run your Python script.

Compare the results.

Try printing:

```
print(client.version()["Version"])
```

You should see the Docker Engine version.

# **Module 3 — Images and image management**

This is where things get interesting.

Remember our Kadavu architecture:

- `sample-app:1.0` is our existing application image.
- `sample-app:2.0` is the new version.
- `sample-app:3.0` is intentionally broken.

Kadavu needs to manage these images.

## **1. How do we access images?**

Through:

```
client.images
```

This is the image manager.

It provides methods such as:

| Method      | Purpose                           |
| ----------- | --------------------------------- |
| `.list()`   | List local images                 |
| `.get()`    | Retrieve an existing local image  |
| `.pull()`   | Download an image from a registry |
| `.build()`  | Build an image from a Dockerfile  |
| `.remove()` | Remove an image                   |

For Stage 2, our primary focus is `list()`, `get()` and `pull()`.

## **2. Listing images**

CLI:

```
docker images
```

Python:

```
images = client.images.list()
```

What happens?

1. Python requests the list of local images.
2. Docker daemon returns image information.
3. SDK converts the results into Python Image objects.
4. We store those objects in `images`.

You can iterate over them:

```
for image in images:    print(image.tags)
```

Let's understand this.

- `for`: Iterates over a collection.
- `image`: Represents one image object during each iteration.
- `image.tags`: Contains the tags associated with that image.

For example:

```
['sample-app:1.0']
['sample-app:2.0']
['nginx:1.27']
```

An image can have multiple tags, so `tags` is a list, not necessarily a single string.

## **3. Getting an existing image**

Suppose we want `sample-app:1.0`.

```
image = client.images.get("sample-app:1.0")
```

This retrieves the image from the local Docker image store.

**Important:** `get()` does not pull an image from Docker Hub.

If the image doesn't exist locally, Docker SDK raises an `ImageNotFound` exception.

We'll study exceptions in Module 8.

## **4. Pulling an image**

CLI:

```
docker pull nginx:1.27
```

Python:

```
image = client.images.pull("nginx:1.27")
```

The argument is the image reference.

Format:

```
repository:tag
```

For example:

```
nginx:1.27
sample-app:2.0
python:3.12-slim
```

If the tag is omitted, Docker generally assumes `latest`.

We should avoid relying on that for Kadavu.

### **A very important design decision**

Look at this situation:

We have:

```
sample-app:1.0
```

It exists locally, but it was never pushed to Docker Hub.

Now Kadavu receives a deployment request for:

```
sample-app:1.0
```

Should it attempt to pull the image?

No. It already has the image.

Imagine pulling an image for every deployment even when it is already available locally. That's unnecessary network traffic and can introduce registry dependencies.

This leads to an important concept.

**Idempotent-style resource lookup:** Check whether the required resource already exists before trying to create or download it.

Our eventual `ensure_image()` function should follow this logic:

**ensure_image(image_tag)**

Does image exist locally?

YES

Return existing image

NO

Try pulling from registry

Return image or raise an error

We'll implement this later, not now.

# **Module 4 — Containers and their lifecycle through Python**

This is probably the most important module in Stage 2.

In Stage 1, you manually did:

```
docker run -d --name green \
  --network kadavu-net \
  sample-app:2.0
```

Now we need to do that through Python.

## **1. Accessing containers**

```
client.containers
```

This is the container manager.

Its important methods include:

| Method      | Purpose                      |
| ----------- | ---------------------------- |
| `.list()`   | List containers              |
| `.get()`    | Retrieve a container         |
| `.run()`    | Create and start a container |
| `.create()` | Create without starting      |
| `.prune()`  | Remove stopped containers    |

## **2. Listing containers**

CLI:

```
docker ps
```

Python:

```
containers = client.containers.list()
```

By default, this returns running containers.

What if we want stopped containers too?

CLI:

```
docker ps -a
```

Python:

```
containers = client.containers.list(all=True)
```

Let's understand `all=True`.

- `all` is a keyword argument.
- `True` is a Python Boolean.
- It tells the SDK to include containers regardless of whether they are running.

Notice that this isn't a command-line flag like `-a`.

It's a named Python argument.

This distinction will come up frequently.

## **3. What does&#x20;**`.run()`**&#x20;actually do?**

Consider:

```
container = client.containers.run(    "nginx:1.27",    detach=True,    name="test-nginx")
```

Let's dissect it.

**Argument 1:&#x20;**`"nginx:1.27"`

The image from which the container will be created.

`detach=True`

This is equivalent to the `-d` flag in:

```
docker run -d nginx:1.27
```

It runs the container in the background and returns a Container object.

`name="test-nginx"`

Equivalent to:

```
--name test-nginx
```

Assigns a predictable name to the container.

### **What if&#x20;**`detach=False`**?**

This is an important distinction.

With:

```
container = client.containers.run(    "nginx:1.27",    detach=False)
```

The SDK waits for the container to finish and returns its logs rather than returning a running Container object.

For a long-running application like Nginx, that means your Python program can remain blocked waiting for it to exit.

For Kadavu, we almost always want:

```
detach=True
```

Because the applications must run independently while Kadavu continues managing deployments.

## **4. Understanding&#x20;**`--network`

Our containers must join:

```
kadavu-net
```

In Python:

```
container = client.containers.run(    "sample-app:2.0",    detach=True,    name="green",    network="kadavu-net")
```

The argument:

```
network="kadavu-net"
```

is equivalent to:

```
--network kadavu-net
```

This is essential.

Otherwise, Nginx won't be able to communicate with the application through the expected Docker network.

## **5. Understanding&#x20;**`ports`

Remember:

```
-p 8080:80
```

In Python, the equivalent is generally:

```
ports={"80/tcp": 8080}
```

But here's the interesting part.

**Kadavu's application containers should not publish host ports.**

Why?

Because only Nginx should be publicly reachable.

Blue and green communicate with Nginx over the internal Docker network.

Therefore, we simply omit the `ports` argument when creating application containers.

## **6. Stopping containers**

CLI:

```
docker stop green
```

Python:

```
container = client.containers.get("green")container.stop()
```

Notice that we first retrieve the container and then call `.stop()` on it.

This is an example of object-oriented programming.

`container` is an object, and `stop()` is one of its methods.

## **7. Removing containers**

CLI:

```
docker rm green
```

Python:

```
container.remove()
```

These are separate operations.

```
container.stop()container.remove()
```

This is what our `stop_and_remove()` function will eventually perform.

Remember from your Stage 1 notes:

- `stop()` gives the application an opportunity to shut down gracefully.
- `remove()` deletes the stopped container.

For a running container, removal normally fails unless you explicitly force it.

For Kadavu, graceful shutdown is preferable.

# **Module 5 — Container objects, attributes and&#x20;**`.reload()`

Extremely important concept

This module is particularly important because it introduces a subtle problem that can cause bugs in deployment software.

## **1. What is a Container object?**

Consider:

```
container = client.containers.get("blue")
```

The SDK gives you a Python object representing the Docker container.

You can inspect its properties:

```
print(container.name)print(container.status)print(container.id)print(container.image.tags)
```

These properties provide information about the container.

But there's a catch.

## **2. Objects are snapshots**

Suppose we do this:

```
container = client.containers.get("blue")print(container.status)
```

It prints:

```
running
```

Now imagine another process stops the container.

Your existing Python object doesn't magically know that.

It might still contain:

```
running
```

Why?

Because the SDK object contains information retrieved during its last inspection.

It isn't continuously synchronised with Docker.

Think of it like taking a photograph.

The photograph shows the state of the container when you took it. It doesn't update when the actual container changes.

## **3. The solution:&#x20;**`.reload()`

```
container.reload()
```

This tells the SDK to fetch the latest container information from Docker.

Now:

```
print(container.status)
```

will reflect the refreshed state.

The correct pattern is:

```
container = client.containers.get("blue")container.stop()container.reload()print(container.status)
```

After the stop operation, we refresh before trusting the status.

This is especially important in Kadavu because deployment decisions depend on the actual container state.

## **4. Understanding&#x20;**`.attrs`

Now let's connect this to something you already know.

In Stage 1, you used:

```
docker inspect blue
```

It returned a huge JSON document describing the container.

In Python:

```
container.attrs
```

provides the corresponding inspection data.

It is a nested Python dictionary.

For example, some useful fields are:

```
container.attrs["Config"]["Image"]
```

The image used to create the container.

```
container.attrs["NetworkSettings"]["Networks"]
```

Information about the networks attached to the container.

```
container.attrs["Config"]["Labels"]
```

Labels associated with the container.

### **What are Docker labels?**

Labels are key-value metadata attached to Docker resources.

Imagine Kadavu creates a container.

It could attach:

```
labels={    "managed_by": "kadavu",    "application": "sample-app",    "environment": "production"}
```

Later, Kadavu can inspect these labels to determine which containers belong to it.

This is useful because your Docker host might contain containers that Kadavu didn't create.

We don't want Kadavu accidentally deleting somebody else's containers!

### **Accessing the IP address**

Your Stage 1 notes used:

```
blue:8000
```

Internally, Docker resolves `blue` to its IP address.

We can inspect that IP:

```
container.attrs["NetworkSettings"]["Networks"]["kadavu-net"]["IPAddress"]
```

This is a nested dictionary lookup.

Read it from left to right:

1. `NetworkSettings`
2. `Networks`
3. `kadavu-net`
4. `IPAddress`

One caution: inspect data can differ depending on networking configuration and Docker state. Always inspect the actual structure rather than assuming every field is populated.

# **Module 6 — Executing commands inside containers**

This is another important capability.

In Stage 1, you ran:

```
docker exec kadavu-proxy nginx -t
```

You were executing a command inside an already-running container.

We can do the same thing through Python.

## **1. The&#x20;**`exec_run()`**&#x20;method**

First, retrieve the container:

```
container = client.containers.get("kadavu-proxy")
```

Then:

```
result = container.exec_run("nginx -t")
```

This executes `nginx -t` inside the container.

The method returns an `ExecResult` object.

It contains two important things:

- Exit code
- Output

## **2. Understanding exit codes**

In Linux, programs communicate whether they succeeded or failed through exit codes.

Conventionally:

| Exit code | Meaning |
| --------- | ------- |
| `0`       | Success |
| Non-zero  | Failure |

For example:

```
nginx -t
```

If the configuration is valid:

```
exit code: 0
```

If the configuration is invalid:

```
exit code: 1
```

This is much better than checking whether the output contains the word `"successful"`.

Why?

Because programs can produce different output messages across versions, but exit codes are the standard mechanism for reporting success or failure.

## **3. Understanding&#x20;**`ExecResult`

```
result = container.exec_run("nginx -t")print(result.exit_code)print(result.output)
```

`result.exit_code` contains the exit status.

`result.output` contains the command's output as bytes by default.

For example:

```
b'nginx: configuration file ... test is successful\n'
```

Why the `b`?

Because it is a Python bytes object.

If you want normal text:

```
print(result.output.decode())
```

`.decode()` converts bytes into a string, typically using UTF-8.

### **Why this matters for Kadavu**

Our `reload_nginx()` function needs to:

1. Execute `nginx -t`.
2. Read its exit code.
3. If non-zero, stop immediately.
4. If zero, execute `nginx -s reload`.

Never reload after a failed configuration test.

That is one of the most important safety guarantees in Kadavu.

# **Module 7 — Logs and streaming**

In Stage 1, you used:

```
docker logs blue
```

And:

```
docker logs -f blue
```

The second command follows the logs continuously.

We need this functionality because Kadavu should eventually provide live deployment logs.

## **1. Getting logs**

Python:

```
container = client.containers.get("blue")logs = container.logs()print(logs.decode())
```

By default, this retrieves the available logs.

## **2. Following logs**

The equivalent of:

```
docker logs -f blue
```

is:

```
logs = container.logs(follow=True)
```

Let's understand `follow=True`.

It tells Docker to keep the log stream open and provide new log output as it becomes available.

## **3. What is a generator?**

This is a Python concept you should understand properly.

Consider:

```
def get_numbers():    yield 1    yield 2    yield 3
```

Unlike a normal function using `return`, a generator produces values progressively.

When you call:

```
numbers = get_numbers()
```

Python doesn't immediately execute the entire function and return a list.

It creates a generator object.

You can consume it:

```
for number in numbers:    print(number)
```

Output:

```
1
2
3
```

Why does this matter?

Imagine an application generates logs continuously.

We don't want Kadavu to wait until the container finishes running before receiving its logs.

We want to receive them as they arrive.

That's why streaming is useful.

## **4. Understanding the return type**

With:

```
logs = container.logs(follow=True, stream=True)
```

The SDK returns an iterable stream of byte chunks.

You can consume it:

```
for chunk in logs:    print(chunk.decode(), end="")
```

Let's understand the arguments:

| Argument      | Meaning                                                   |
| ------------- | --------------------------------------------------------- |
| `follow=True` | Keep following new logs                                   |
| `stream=True` | Return an iterator instead of collecting all output first |

These are different concepts.

- `follow` controls whether we keep waiting for future logs.
- `stream` controls how the logs are delivered to our Python code.

For Kadavu, the eventual `stream_logs()` function should expose a generator or iterator that allows the rest of the application to consume log chunks progressively.

# **Module 8 — Exceptions and error handling**

Now we get to something that separates a toy script from proper software.

Docker operations can fail.

We need to anticipate that.

## **1. What is an exception?**

Consider:

```
x = 10 / 0
```

Python raises:

```
ZeroDivisionError
```

An exception represents an error condition during program execution.

Docker SDK has its own exception hierarchy.

Some useful exceptions:

| Exception                       | When it occurs                                                        |
| ------------------------------- | --------------------------------------------------------------------- |
| `docker.errors.ImageNotFound`   | Requested image doesn't exist locally                                 |
| `docker.errors.NotFound`        | Requested Docker resource doesn't exist                               |
| `docker.errors.APIError`        | Docker daemon reports an API error                                    |
| `docker.errors.DockerException` | General Docker SDK/connection-related error                           |
| `docker.errors.ContainerError`  | A container run operation fails under relevant non-detached execution |

There are more, but these are enough to begin.

## **2. Understanding&#x20;**`try`**&#x20;and&#x20;**`except`

Consider:

```
try:    image = client.images.get("sample-app:99.0")except docker.errors.ImageNotFound:    print("Image does not exist")
```

Let's understand this.

`try`

Execute the code inside this block.

`except`

If the specified exception occurs, execute this block instead.

In this example, if the image doesn't exist locally, Docker SDK raises `ImageNotFound`, and we handle it.

Without the `except`, the exception propagates and can terminate the program if nobody else handles it.

## **3. Why do we need our own exceptions?**

This is an architectural decision.

Imagine our entire Kadavu application imports:

```
docker.errors.ImageNotFounddocker.errors.APIErrordocker.errors.NotFound
```

That means our deployment pipeline needs to understand Docker SDK's internal error types.

That's undesirable.

Our deployment pipeline should understand deployment concepts, not Docker SDK implementation details.

For example:

```
ImageNotAvailable
ContainerStartFailed
NginxConfigInvalid
```

These are our own exceptions.

We can create them using Python classes:

```
class ImageNotAvailable(Exception):    pass
```

Let's understand this.

- `class` defines a new class.
- `ImageNotAvailable` is its name.
- `Exception` is its parent class.
- `pass` means the class has no additional implementation yet.

Now we can raise it:

```
raise ImageNotAvailable("Unable to obtain the requested image")
```

`raise` explicitly triggers an exception.

## **4. Translating Docker exceptions into Kadavu exceptions**

Imagine `ensure_image()` tries to retrieve an image.

Docker SDK raises:

```
docker.errors.ImageNotFound
```

Our function catches it, tries to pull the image, and if that fails, raises:

```
ImageNotAvailable
```

The rest of Kadavu only needs to understand `ImageNotAvailable`.

This creates a clean separation:

**Deployment pipeline**

Understands Kadavu exceptions

**Kadavu Docker module**

Translates low-level errors into meaningful errors

**Docker SDK**

Communicates with Docker daemon

This is called abstraction.

We hide implementation details behind a cleaner interface.

And that's exactly what we're trying to build with `docker_ops.py`.

# **Module 9 — Designing Kadavu's Docker interface**

Now we've learned the individual Docker SDK operations.

We need to combine them into a clean module.

Before that, understand one important software engineering principle.

## **1. Why are we creating&#x20;**`docker_ops.py`**?**

Imagine your project eventually has:

```
kadavu/
├── main.py
├── docker_ops.py
├── deploy.py
├── health.py
├── nginx.py
└── database.py
```

Each module has a responsibility.

`docker_ops.py` should be responsible for communicating with Docker.

`deploy.py` shouldn't need to know how Docker SDK works internally.

For example, your deployment pipeline should be able to say:

```
start_container(...)
```

It shouldn't need to know all the details of `client.containers.run()`.

This is called **encapsulation**: hiding internal implementation details behind a clean interface.

## **2. The six functions we'll design**

Let's discuss what each function should do.

### **Function 1:&#x20;**`ensure_image()`

Responsibility: Make sure an image is available locally.

Expected behaviour:

1. Check whether the image exists locally.
2. If it exists, return it.
3. Otherwise, try pulling it.
4. If pulling fails, raise our own exception.

CLI equivalent:

```
docker pull image:tag
```

But our function is smarter because it checks locally first.

### **Function 2:&#x20;**`start_container()`

Responsibility: Create and start an application container.

It should support:

- Image name and tag.
- Container name.
- Docker network.
- Labels.

Remember our requirements:

- Must use `kadavu-net`.
- Must not publish host ports.
- Must run detached.
- Must not silently replace an existing container.

**My recommendation:** If the container name already exists, raise a meaningful exception. Don't automatically replace it.

Why? Imagine an existing container is serving production traffic. Silently replacing it would be disastrous.

### **Function 3:&#x20;**`stop_and_remove()`

Responsibility: Gracefully stop and remove a container.

CLI equivalents:

```
docker stop blue
docker rm blue
```

Here's an interesting concept: **idempotency**.

An operation is idempotent when repeating it produces the same final result as performing it once.

Imagine:

1. Kadavu removes a container.
2. Kadavu crashes before updating its database.
3. Kadavu restarts.
4. It attempts to remove that same container again.

Should it crash because the container doesn't exist?

No.

For a cleanup operation, the absence of the container should generally count as success.

This makes cleanup safe to retry.

### **Function 4:&#x20;**`get_status()`

Responsibility: Retrieve the current container state.

We need to distinguish:

| Situation | Meaning                 |
| --------- | ----------------------- |
| Running   | Container is running    |
| Exited    | Container stopped       |
| Not found | Container doesn't exist |

Also consider the exit code.

For example:

```
Status: exited
Exit code: 1
```

This tells us that the container terminated with a non-zero exit code.

Remember to call `.reload()` before trusting the status.

One more important distinction: `running` does not mean healthy. A container can be running while its application is broken.

That's why we have Stage 3: Health Checks.

### **Function 5:&#x20;**`stream_logs()`

Responsibility: Expose container logs progressively.

It should:

- Retrieve the specified container.
- Follow logs.
- Stream output.
- Allow the caller to consume the output incrementally.

Ideally, this function behaves like a generator.

### **Function 6:&#x20;**`reload_nginx()`

Responsibility: Safely apply the new Nginx configuration.

The order is non-negotiable:

```
Execute nginx -t
       |
       v
Check exit code
       |
       +---- Failure ----> Raise NginxConfigInvalid
       |
       v
Execute nginx -s reload
       |
       v
Check reload result
       |
       v
Return success
```

Never reload when validation fails.

Also remember: a successful reload command is not necessarily proof that every aspect of the intended routing is working. Later, we'll need to verify the actual traffic switch.

## **3. What your interface should look like**

These are suggested design signatures, not implementations. You should decide the exact arguments and return contracts yourself.

| Function          | Suggested inputs             | Suggested return       |
| ----------------- | ---------------------------- | ---------------------- |
| `ensure_image`    | Image reference              | Image object           |
| `start_container` | Image, name, network, labels | Container object       |
| `stop_and_remove` | Container name               | Nothing / success      |
| `get_status`      | Container name               | Status information     |
| `stream_logs`     | Container name               | Iterator of log chunks |
| `reload_nginx`    | Proxy container name         | Success or exception   |

For your custom exceptions, start with:

```
class ImageNotAvailable(Exception):    passclass ContainerStartFailed(Exception):    passclass NginxConfigInvalid(Exception):    pass
```

You can add more if you discover a genuine need.

Don't create 15 exception classes just because you can. We want a clean design, not an exception zoo.

# **Your learning checklist**

Here's the order I'd like us to follow.

**Stage 2 progress**

# **0/12**

Create and activate the Kadavu virtual environment

Install the docker Python package

Connect using docker.from_env()

Print the Docker daemon version

List all containers, including stopped ones

Retrieve a container and inspect its attributes

Start a throwaway container with detach=True

Execute nginx -t through Python

Stream container logs

Experiment with Docker exceptions

Design six function signatures and docstrings

Review the interface before implementing anything

# **Let's actually begin**

I don't want you to read all this and immediately start implementing six functions. Let's get our hands dirty.

**Exercise 1 — Setup and connection**

First, execute these commands:

```
cd ~/kadavu

python3 -m venv venv

source venv/bin/activate

pip install docker
```

A quick explanation of the flags and commands:

- `python3`: Runs Python 3.
- `-m`: Runs a Python module as a script.
- `venv`: Python's built-in virtual environment module.
- `source`: Executes a shell script in your current shell environment.
- `activate`: Activates the virtual environment.
- `pip install docker`: Installs the Docker SDK.

Create:

```
kadavu/
└── scratch.py
```

Write the three lines we discussed:

```
import dockerclient = docker.from_env()print(client.version())
```

Run it:

```
python scratch.py
```

**Your first task:** Get this working and show me the output.

Then we'll explore the client object together, experiment with `containers.list()`, inspect actual container objects, and understand what Python is receiving from Docker.

We'll proceed one experiment at a time. I want you to understand every method we use, not memorise six function implementations.

And remember our Kadavu philosophy:

**Do it by hand → Understand it → Automate it → Prove it works.**


# Python Execution Guard, Test Naming, and Container Startup Logic

This document breaks down the mechanics, naming conventions, execution logic, and under-the-hood behavior of the following Python snippet:

```python
if __name__ == "__main__":
    for name, net in [("t1", "kadavu-net"), ("t1", "kadavu-net"), ("t3", "nope")]:
        try:
            c = start_container("hello-world:latest", name, container_network=net)
            print("started:", c.name)
        except ContainerStartFailed as err:
            print("FAILED:", err)
```

---

## 1. Under the Hood: `if __name__ == "__main__":`

### What is `__name__`?
In Python, variables wrapped in double underscores (`__`) are called **dunder** (double underscore) attributes. They are special metadata variables managed automatically by the Python interpreter.

Every `.py` file is treated as a **module**. Before executing a single line of code inside a module, the Python interpreter creates a global namespace dictionary (`globals()`) for that file and populates several built-in attributes, including `__name__`.

### How Python Assigns `__name__`
The value assigned to `__name__` depends entirely on the **entry point** of execution:

| Execution Method | Command / Syntax | Value of `__name__` | Result of `if __name__ == "__main__":` |
| :--- | :--- | :--- | :--- |
| **Direct Execution** | `python script.py` | `"__main__"` | `True` (Block runs) |
| **Module Execution** | `python -m script` | `"__main__"` | `True` (Block runs) |
| **Imported as Module** | `import script` | `"script"` (the module name) | `False` (Block is skipped) |

### Why This Pattern Matters (Modularity & Side Effects)
When Python imports a module (`import script`), it **executes the entire file from top to bottom** to load function and class definitions into memory. 
* Without the `if __name__ == "__main__":` guard, any top-level operational code (like spinning up Docker containers, deleting files, or making network calls) would execute immediately upon import.
* Wrapping test or driver code inside this guard separates **library definitions** (reusable functions like `start_container`) from **script execution** (running smoke tests).

---

## 2. Test Naming Conventions & Data Design

The list `[("t1", "kadavu-net"), ("t1", "kadavu-net"), ("t3", "nope")]` is a **table-driven test** (or parameterized smoke test) designed to validate happy paths and edge-case failures in a single loop.

### Container Name Conventions (`t1`, `t3`)
* **`t` prefix:** Standard shorthand for **test** (e.g., `t1` = Test Case 1, `t3` = Test Case 3). Short identifiers prevent hitting container name length limits and make terminal logs easy to scan.
* **Why `t2` is missing:** Look at the second tuple: `("t1", "kadavu-net")`. The author intentionally reused `"t1"` instead of moving to `"t2"` to test **name collision handling**. (Notice how `"t3"` still holds the 3rd index position, maintaining positional alignment with the test sequence).

### Network Name Conventions (`kadavu-net`, `nope`)
* **`kadavu-net`:** Follows standard Docker naming conventions (`<project-or-environment>-net`). It represents a valid, pre-existing custom bridge network.
* **`nope`:** A classic developer convention for a **negative test sentinel**—a deliberately invalid, non-existent resource name used to trigger a predictable error without ambiguity.

---

## 3. Execution Logic & Control Flow

The loop iterates over a list of 2-element tuples, unpacking each tuple into `name` and `net`, and executes a `try...except` block for each test case.

### Step-by-Step Walkthrough

#### Iteration 1: `("t1", "kadavu-net")` — The Happy Path
1. **Unpacking:** `name = "t1"`, `net = "kadavu-net"`.
2. **Execution:** `start_container()` calls the container runtime (e.g., Docker SDK or CLI) to pull/create `"hello-world:latest"`, assign the name `"t1"`, and attach it to `"kadavu-net"`.
3. **Outcome:** Succeeds. Returns a container object `c`, and prints `started: t1`.

#### Iteration 2: `("t1", "kadavu-net")` — Duplicate Resource Collision
1. **Unpacking:** `name = "t1"`, `net = "kadavu-net"`.
2. **Execution:** Attempts to create a second container with the exact same name `"t1"`.
3. **Under the Hood:** Container engines enforce unique names per daemon instance (e.g., Docker returns HTTP `409 Conflict: The container name "/t1" is already in use`).
4. **Outcome:** `start_container()` catches the underlying daemon/API error and raises a custom exception: `ContainerStartFailed`. The `except` block catches it, binds the exception instance to `err`, and prints `FAILED: <error message>` without crashing the loop.

#### Iteration 3: `("t3", "nope")` — Missing Dependency / Network Error
1. **Unpacking:** `name = "t3"`, `net = "nope"`.
2. **Execution:** Attempts to create container `"t3"` and attach it to network `"nope"`.
3. **Under the Hood:** During container sandbox setup, the runtime looks up `"nope"` in its network store. Finding nothing (e.g., Docker HTTP `404 Not Found: network nope not found`), it aborts startup.
4. **Outcome:** Raises `ContainerStartFailed`. The `except` block catches it and prints `FAILED: <error message>`.

---

## 4. Key Under-the-Hood Mechanics

### Tuple Unpacking (`for name, net in ...`)
In Python, `for name, net in list_of_tuples:` performs **sequence unpacking** on every iteration. Under the hood, Python executes the `UNPACK_SEQUENCE` bytecode instruction, verifying that each item in the iterable has a length of exactly `2` before assigning index `0` to `name` and index `1` to `net`.

### Custom Exception Wrapping (`except ContainerStartFailed as err:`)
* **Why wrap errors?** Raw errors from libraries (like `docker.errors.APIError` or `subprocess.CalledProcessError`) expose low-level implementation details. Good library functions catch those raw errors and raise a clean, domain-specific exception like `ContainerStartFailed`.
* **Graceful Degradation:** Without `try...except`, Iteration 2 would raise an unhandled exception, halting the Python process immediately and preventing Iteration 3 from ever running. Catching the specific exception allows the test harness to log failures and continue through the remaining test matrix.

When you use from e across multiple functions, Python builds a linked list of exception objects stored inside the __cause__ attribute—and you can inspect or print that entire chain at runtime using Python's built-in traceback module.
Here is a detailed look at how that chain is structured in memory, how to print all three errors together, and a complete set of Markdown notes you can copy directly.

1. How the Chain Works in Memory & Printing It

In your script, err is not just a single error; it is the head of a singly linked list of exceptions:
Show Code
Download diagram SVG

How to Print All Three Errors When Testing

In your if __name__ == "__main__": block, print("Failed with error:", err) only prints the outer message of Level 3. If you want to see the full 3-level chain during debugging without crashing your loop, import traceback and call traceback.print_exc():
python
import traceback

if __name__ == "__main__":
    for name, net in [("t1", "kadavu-net"), ("t3", "kadavu-net"), ("t2", "thankan")]:
        try:
            c = start_container(image_tag="hello-world:thankan", container_name=name, container_network=net)
            print("Started", c.name)
        except ContainerStartFailed as err:
            print("Failed with error:", err)
            traceback.print_exc()  # Prints Level 1 -> Level 2 -> Level 3 with exact line numbers!
Use code with caution.

2. Detailed Markdown Notes (Copy-Paste Ready)

markdown
# Python Exception Chaining (`as e` & `from e`) — Deep Dive Notes

## 1. Anatomy of `except ... as e:` and `raise ... from e`

Consider this pattern from `start_container()`:

```python
except ImageNotAvailable as e:                                           # 1st e
    raise ContainerStartFailed(f"Image '{image_tag}' unavailable: {e}") from e
    #                                                              ▲         ▲
    #                                                            2nd e     3rd e
```

| Occurrence | Role | Under-the-Hood Behavior |
| :--- | :--- | :--- |
| **1st `e`** (`as e`) | **Binding** | Binds the caught exception instance (an object containing message, stack frames, and metadata) to the local variable `e`. Python automatically runs `del e` when exiting the `except` block. |
| **2nd `e`** (`{e}`) | **String Formatting** | Calls `e.__str__()` to extract only the human-readable text message for the new error's description. |
| **3rd `e`** (`from e`) | **Explicit Chaining** | Attaches the entire original exception object (`e`) to the new exception's `.__cause__` attribute, preserving stack traces and line numbers. |

---

## 2. Multi-Layer Exception Chaining (Train-Car Model)

When multiple functions catch and re-raise exceptions using `from e`, Python builds a **singly linked list** of errors via `.__cause__`. Nothing is overwritten; each layer wraps the previous one.

### Execution Trace for `"hello-world:thankan"` (Missing Image Tag)

1. **Origin (`docker.errors.NotFound`)**
   * **Where:** `client.images.pull("hello-world:thankan")` inside `ensure_image()`.
   * **State:** Root cause object created with Docker's HTTP `404` details and exact line number.
2. **First Wrap (`ImageNotAvailable`)**
   * **Where:** `except docker.errors.NotFound as e:` → `raise ImageNotAvailable(...) from e`
   * **State:** `ImageNotAvailable.__cause__` points to `docker.errors.NotFound`.
3. **Second Wrap (`ContainerStartFailed`)**
   * **Where:** `except ImageNotAvailable as e:` → `raise ContainerStartFailed(...) from e`
   * **State:** `ContainerStartFailed.__cause__` points to `ImageNotAvailable` (which still points to `docker.errors.NotFound`).

### Memory Chain Visualization
```text
err (ContainerStartFailed)
 └── .__cause__ ──▶ ImageNotAvailable
                     └── .__cause__ ──▶ docker.errors.NotFound (Root Cause)
```

---

## 3. Implicit vs. Explicit Chaining (`__context__` vs. `__cause__`)

Python distinguishes between two types of exception chaining:

| Feature | Implicit Chaining (`raise NewError()`) | Explicit Chaining (`raise NewError() from e`) |
| :--- | :--- | :--- |
| **Attribute Set** | `new_err.__context__ = old_err` | `new_err.__cause__ = old_err` (also sets `__suppress_context__ = True`) |
| **Meaning** | An unexpected secondary error occurred *while* handling the first error. | The developer intentionally translated `old_err` into a domain-specific `NewError`. |
| **Traceback Banner** | *"During handling of the above exception, another exception occurred:"* | *"The above exception was the direct cause of the following exception:"* |

---

## 4. Variable Scoping Rules for `as e`

Reusing the variable name `e` across multiple `except` blocks is completely safe:

1. **Mutually Exclusive Branches:** In a single `try` block with multiple `except` clauses, at most one `except` block executes per exception.
2. **Automatic Cleanup:** At the end of every `except ExceptionType as e:` block, Python implicitly executes `del e` so the exception object (and its stack frame references) does not stay alive in local memory and cause circular reference leaks.
3. **Function Isolation:** Variables inside `ensure_image()` and `start_container()` live in separate local stack frames (`locals()`).

---

## 5. Inspecting the Chain at Runtime

When catching the top-level exception (`except ContainerStartFailed as err:`), you can inspect or print the hidden chain without crashing the program:

```python
import traceback

try:
    c = start_container("hello-world:thankan", "t1")
except ContainerStartFailed as err:
    # 1. Print clean summary for end users
    print("User message:", err)

    # 2. Walk the __cause__ chain programmatically
    cause = err.__cause__
    while cause is not None:
        print("Caused by:", type(cause).__name__, "->", cause)
        cause = cause.__cause__

    # 3. Print full multi-level stack trace for developers
    traceback.print_exc()
```
# Kadavu Stage 2: Docker from Python (docker_ops.py) Notes

Status so far: Modules 1 to 9 read, `ensure_image`, `find_container`, `start_container` and `stop_and_remove` written and reviewed. Remaining: `get_status`, `reload_nginx`, `stream_logs`, and the leftover-container fix inside `start_container`.

Working rule for the project: do it by hand, understand it, automate it, prove it works.

---

## 1. Big picture

- The `docker` CLI is only a client. It talks to the Docker daemon over a Unix socket (`/var/run/docker.sock`) using a REST API.
- `docker-py` (`pip install docker`, `import docker`) is another client of the same API. Kadavu uses it instead of `subprocess` because it gives structured Python objects, proper exceptions, and log streaming, with no parsing of terminal text.
- `client = docker.from_env()` builds a `DockerClient` using environment settings (`DOCKER_HOST` and so on). On Ubuntu it defaults to the Unix socket.
- `docker_ops.py` has one job: talk to Docker. The deploy code later should never need to know docker-py exists. This is encapsulation and abstraction in practice.

### Object composition behind `client.containers.list()`

- `client` is a `DockerClient` object.
- `client.containers` is a `ContainerCollection` object stored as an attribute (a "has-a" relationship).
- `.list()` is a method on that collection.
- It is a chain of attribute access ending in a method call, not three nested functions.
- Collections (plural manager: `ContainerCollection`, `ImageCollection`) are separate from single items (`Container`, `Image`).

---

## 2. Strings versus objects (a point that caused confusion)

Two different things get called "image":

| Thing | Type | Example |
|---|---|---|
| The reference you pass in | `str` | `"hello-world:latest"` |
| What `images.get()` or `ensure_image()` returns | `Image` object | `<Image: 'hello-world:latest'>` |

- The string is a label used to ask for the object. The object holds `.id`, `.tags` (a list, plural), size, and so on.
- `.tag` does not exist. `.tags` is a list and an image can carry several tags.
- `containers.run()` accepts either. Passing the object makes docker-py swap it for `image.id`.

### Experiment result (confirmed)

```
c1 = run("hello-world:latest", ...)   -> Config.Image = hello-world:latest
c2 = run(image_object, ...)           -> Config.Image = sha256:d773b304...
```

- Passing the string records the human-readable tag. Passing the object records an unreadable hash.
- Kadavu needs the tag recorded so a container can answer "which version am I?".
- Decision: call `ensure_image(image_tag)` only for its side effect (pull if missing), then pass the original string to `run()`.
- Rename the parameter `image_tag` to avoid ambiguity. In `run(image=image_tag, ...)`, the left `image=` is docker-py's fixed keyword and the right side is your variable.

---

## 3. Exceptions: how they travel and how we translate them

### Propagation

- An exception propagates UP the call chain: from where it is raised, to the caller, to the caller's caller, until something catches it or the program crashes. (Tracebacks print in call order, which makes it feel like "down".)
- The `except` does not need to be in the same `try` or the same function.
- Python's rule: check for a matching `except` in the current function, else end the function and check the caller at the call line, and repeat.
- Code after the raise point is skipped.
- `except` only matches that type or its subclasses.
- An `except` that does not re-raise stops the exception. `find_container` does this: `NotFound` becomes `return None`, so nothing propagates.

### Why `ensure_image` did not crash earlier

A `raise` only fires if execution reaches it. `hello-world:latest` was already local, so `images.get()` succeeded and no `except` ran. Three paths exist: image local, pull succeeds, pull fails. Early tests only covered the first.

### The docker-py exception family (relevant parts)

```
DockerException
  APIError
    NotFound
      ImageNotFound
```

- `ImageNotFound` is a subclass of `NotFound`, which is a subclass of `APIError`. Always catch the most specific first.
- `ContainerNotFound` does not exist. The class is `docker.errors.NotFound`.
- Connection-level problems (daemon down, socket missing) raise `DockerException`, which is NOT an `APIError`.
- Decision: `find_container` only catches `APIError`. A dead daemon crashing loudly with a raw error is acceptable for this learning project.

### Translation pattern

Catch a low-level docker-py error, raise one of Kadavu's own exceptions. The rest of Kadavu then only needs to know Kadavu exceptions.

```python
class ImageNotAvailable(Exception): pass
class ContainerStartFailed(Exception): pass
class FetchContainerError(Exception): pass
class CleanupFailed(Exception): pass
```

Rule: do not add a class unless you can say what the caller would do differently with it.

### `from e` (exception chaining)

- `raise NewError(...) from e` attaches the original as `__cause__`.
- Without it, the traceback says "During handling of the above exception, another exception occurred" (reads like an accident). With it: "The above exception was the direct cause of the following exception".
- The message text can already include `{e}`. `from e` preserves the original exception object for type checks and debugging. It is optional but a good habit in translation layers.

### Bugs hit and the rules they teach

| Bug | Rule |
|---|---|
| `contianer_name` typo | A misspelled name only fails when that line runs (`NameError`), often on the failure path |
| `except APIError` (not imported) | An `except` expression is evaluated only when an exception occurs. Use `docker.errors.APIError` |
| `docker.errors.ContainerNotFound` | Check real names with `dir(docker.errors)` |
| `from {e}` | Braces create a set. Braces belong only inside f-strings. Outside, write `from e` |
| `as err` but `{e}` or `from e` in the body | The name after `as` is the only name that exists in that block (`NameError` or `UnboundLocalError`) |
| `from e` with no active `except` | There is no `e`. With no original error, write a plain `raise` with no `from` |
| Missing `f` before the quote | Braces print literally |
| `def` with no body | `IndentationError`. Use `pass` as a placeholder |
| `except` with no `try` | Syntax error |
| Bare `raise` outside an `except` | `RuntimeError: No active exception to reraise` |
| `ContainerStartfail` vs `ContainerStartFailed` | Names must match exactly, including capitals |
| `containers.get(..., all=True)` | `get()` takes no `all`. `all=True` belongs to `list()` |

### Why the test loop also needs `try/except`

The `try/except` inside a function translates and re-raises. It does not handle. The caller decides what to do. Without the loop's `except ContainerStartFailed`, the first failure would crash the script. In real Kadavu, the deploy code is that caller.

---

## 4. The functions

### 4.1 `ensure_image(image_tag)`

Purpose: make sure an image exists locally.

- `client.images.get(tag)` looks only at local images. It never pulls.
- `ImageNotFound` means "not local", so fall back to `client.images.pull(tag)`.
- A failed pull raises `NotFound` (bad tag or repo) or `APIError` (other trouble). Both are translated to `ImageNotAvailable` with `from e`.
- Always use explicit tags. `latest` is a movable label, and old docker-py versions pull every tag when none is given.
- Optional cleanups: the two `except` branches do the same thing so they could merge into one `APIError` branch; drop the doubled `Error:` prefix in the message.

### 4.2 `find_container(container_name)`

Purpose: look a container up by name.

| What happens in `get()` | Result |
|---|---|
| exists | returns the container object |
| `NotFound` | caught, returns `None` (expected answer, not a failure) |
| other `APIError` | raises `FetchContainerError` |
| non-`APIError` (daemon unreachable) | escapes as-is (accepted for now) |

- `containers.get()` finds stopped containers too.
- The name was changed from `ensure_container` because it only looks up, it does not ensure anything.
- Do not make "missing" raise. A previous attempt did that and would have rejected every fresh deploy at the name check.
- Avoid bare `except Exception`: it relabels your own typos as Docker problems.

### 4.3 `start_container(image_tag, container_name, container_network="kadavu-net", container_labels=None)`

Order of checks (cheapest and most likely to fail first):

1. Name check via `find_container`. If taken, raise `ContainerStartFailed`. A `FetchContainerError` here is translated to `ContainerStartFailed`.
2. `ensure_image`. `ImageNotAvailable` is translated to `ContainerStartFailed` (design choice: the caller only catches one type).
3. `client.containers.run(image=image_tag, name=container_name, detach=True, network=container_network, labels=container_labels)`, with `APIError` translated to `ContainerStartFailed`.

Requirements and reasons:

- `name=` is essential. Without it Docker invents a random name and the name check can never match.
- `detach=True` so the container runs in the background (the equivalent of `-d`). With `detach=False`, `run()` blocks and returns logs.
- `network="kadavu-net"` so Nginx can reach it by name.
- No `ports=`. Only Nginx is public. Blue and green stay private on the network.
- Do not silently replace an existing container. Raising is safer than overwriting something that might be serving traffic.
- Image check after the name check avoids pulling a large image only to learn the name is taken.
- Labels (e.g. `managed_by: kadavu`) let Kadavu recognise its own containers later and avoid touching others.
- Whether `start_container` should call `ensure_image` itself: decided yes, so callers cannot forget the precondition.

Observed output from the test loop:

```
Started t1
Failed with error: Container 't1' already exists
Failed with error: Could not start 't2': 404 ... /containers/d9264801.../start: Not Found
  ("failed to set up container networking: network thankan not found")
```

The "already exists" case prints no "found locally" line because the name check raises before `ensure_image` runs. That is the cheap-check-first ordering working.

### 4.4 `stop_and_remove(container_name)`

Purpose: retire a container. After the call, no container with that name exists.

Current version (yours):

```python
def stop_and_remove(container_name):
    try:
        container = find_container(container_name)
    except FetchContainerError as e:
        raise CleanupFailed(f"Container finding failed:{e}") from e
    if container is None:
        return False
    try:
        container.stop()
    except docker.errors.APIError as e:
        raise CleanupFailed(f"Container stopping failed:{e}") from e
    try:
        container.remove()
    except docker.errors.APIError as e:
        raise CleanupFailed(f"Container removing failed:{e}") from e
    return True
```

Design decisions:

- **Idempotent.** A missing container counts as success. Reasons: the goal is "no container with this name exists"; cleanup must be safe to retry (Kadavu may crash after removal but before updating its database); the leftover fix in `start_container` depends on it.
- Returns `True` if it removed something, `False` if it was already gone. The caller can ignore the value or use it.
- "Missing" is quiet, "cannot even look" is loud (`CleanupFailed`).
- `stop()` is graceful: SIGTERM, wait (10 seconds default), then SIGKILL. `kill` would cut in-flight requests. `remove()` fails on a running container unless forced.
- Stop and remove are kept in separate `try` blocks so the message says which step failed. The caller still sees one `CleanupFailed`.
- `ContainerDoesNotExist` was dropped as a class because missing is not an error here.

Still to verify by running: running container, missing name, same name twice, created-but-never-started (does `stop()` complain about a container that was never running?). Check the return value of each.

---

## 5. The leftover half-created container

This is the open bug in `start_container`.

- `docker run` is really `create` then `start`. docker-py's `containers.run()` does both.
- Create reserves the name and records the config (including the network name). It does not attach the container to the network.
- Start is when Docker sets up networking and discovers a missing network.
- Evidence: the error URL ended in `/start` and contained a container ID. IDs only exist after creation.
- Result: a container in `Created` state stays behind. The next `start_container` with that name hits "already exists", so a failed deploy blocks its own retry.
- This behavior depends on Docker version (older versions rejected a missing network at create time). API v1.52 appears to defer the check to start.

Verify by hand:

```
docker create --network thankan --name x1 hello-world:latest
docker ps -a        # expect x1 in Created state
docker rm x1
```

Planned fix: in the `except` around `run()`, call `stop_and_remove(container_name)` before raising `ContainerStartFailed`.

- Safe because the name check at the top guarantees no container of that name existed beforehand, so only the half-made one is removed. The old container (e.g. `blue`) is never touched, and nothing is being replaced.
- Open question: `stop_and_remove` can itself raise `CleanupFailed`. If cleanup fails while handling a start failure, which error should the caller see? Suggested lean: the original start failure, since cleanup failure is secondary. Your decision.

---

## 6. Remaining function specs (no code, spec only)

### `get_status(container_name)`

- Purpose: report current state: running, exited (with exit code), or not found.
- Must be fresh: call `container.reload()` first, because a container object is a snapshot.
- SDK: `find_container`, `container.reload()`, `container.status`, `container.attrs["State"]["ExitCode"]`.
- Decide what a missing container returns (small dict or tuple). The caller must tell "not found" from "exited".
- Running does not mean healthy. Health checks come in Stage 3.

### `reload_nginx(proxy_container_name)`

- Purpose: apply a new Nginx config safely.
- Run `nginx -t` first via `container.exec_run("nginx -t")`. If the exit code is non-zero, raise `NginxConfigInvalid` and never reload.
- If zero, run `nginx -s reload` and check that exit code too.
- `exec_run` returns an object with `.exit_code` and `.output` (bytes, so `.decode()` for text).
- Use exit codes, not output text, to decide success.
- Include the test output in the exception.
- A missing or stopped proxy container is a different failure from an invalid config.
- A successful reload does not prove the routing works. Verify the actual switch later.

### `stream_logs(container_name)`

- Purpose: let the caller read logs as they arrive.
- SDK: `container.logs(stream=True, follow=True)` returns an iterator of byte chunks.
- `follow` and `stream` are different: `follow=True` keeps waiting for new logs, `stream=True` delivers them incrementally instead of collecting everything first.
- Make the function a generator with `yield` so the caller can loop. Decide where to decode bytes.
- A missing container should raise one of your exceptions.
- Consider making `follow` optional: following a finished container ends immediately, following a live one never ends.

### Suggested order

`stop_and_remove` (finish tests), `get_status`, leftover fix, `reload_nginx`, `stream_logs` (most self-contained, can wait if time is short).

---

## 7. Container object facts to remember

- A `Container` object is a snapshot of the last inspection. Call `.reload()` before trusting `.status`.
- `container.attrs` is the `docker inspect` JSON as a nested dict. Examples: `attrs["Config"]["Image"]`, `attrs["Config"]["Labels"]`, `attrs["NetworkSettings"]["Networks"]["kadavu-net"]["IPAddress"]`.
- `client.containers.list()` returns running containers only. Use `list(all=True)` for stopped ones too. This is a Python keyword argument, not a CLI flag.
- Exit codes: `0` success, non-zero failure.

---

## 8. Code hygiene decisions

- Put test calls under `if __name__ == "__main__":` so importing the file never touches Docker.
- Necessary: `name=` in `run()`, the exception classes defined and spelled consistently, `from e` not `from {e}`, plain string passed to `run()`.
- Optional polish: extra exception classes, `from e` everywhere, blank-line style, `x is None` instead of `x == None`, dropping a redundant `else` after a `raise`.
- Pace decision: keep the number of review rounds low, mention only things that break behavior.

---

## 9. Self-test questions

1. Why does `run(image_object)` record a `sha256:` instead of the tag?
2. Which exception does `containers.get()` raise for a missing container, and why does `find_container` return `None` instead of raising?
3. Why is `NotFound` caught before `APIError`?
4. What does `from e` change in a traceback, and what does it store?
5. Why can a `NameError` hide inside an `except` branch until a failure actually happens?
6. Why must `stop_and_remove` treat a missing container as success?
7. What does `containers.run()` do in two steps, and why does that leave junk behind on a bad network?
8. Why is the name check placed before `ensure_image`?
9. Why must `get_status` call `.reload()`?
10. Why does `reload_nginx` use exit codes instead of reading output?

## 10. Next actions

- [ ] Run the four-case `stop_and_remove` table and record return values
- [ ] Confirm the half-created container with `docker create --network thankan ...`
- [ ] Add cleanup call in `start_container` and decide which error wins
- [ ] Write `get_status`
- [ ] Write `reload_nginx` and `NginxConfigInvalid`
- [ ] Write `stream_logs`

# Stage 2 Notes: Docker from Python (the coding phase)

These continue from the Module 1 to 9 notes you already have. This part covers what we actually built and every doubt you raised, in the order it came up.

## 1. The final module at a glance

| Function | Job | Returns | Raises |
|---|---|---|---|
| `ensure_image(image_tag)` | Make sure the image exists locally, pull if missing | `Image` object | `ImageNotAvailable` |
| `find_container(name)` | Look up a container by name, any state | `Container` or `None` | `FetchContainerError` |
| `start_container(image_tag, name, network, labels)` | Create and start a container | `Container` | `ContainerStartFailed` |
| `stop_and_remove(name)` | Retire a container | `True` (removed) or `False` (already gone) | `CleanupFailed` |
| `get_status(name)` | Fresh state of a container | dict: `container_name`, `status`, `exit_code` | `StatusCheckFailed` |
| `reload_nginx(proxy_name)` | Test config, then reload | `True` | `NginxConfigInvalid`, `ReloadNginxFailed` |
| `stream_logs(name, follow=False)` | Generator of decoded log chunks | yields `str` | `StreamLogsFailed` |

Custom exceptions defined: `ImageNotAvailable`, `ContainerStartFailed`, `FetchContainerError`, `CleanupFailed`, `StatusCheckFailed`, `NginxConfigInvalid`, `ReloadNginxFailed`, `StreamLogsFailed`.

## 2. Exceptions: the core ideas

### 2.1 Translation layers
Docker SDK errors (`NotFound`, `APIError`) are low-level. The rest of Kadavu should only know our own exception types, so each function catches the docker error and raises one of ours. The deploy code writes `except ContainerStartFailed`, never `except docker.errors...`.

### 2.2 The class hierarchy (order of except blocks matters)
`ImageNotFound` is a subclass of `NotFound`, which is a subclass of `APIError`, which is a subclass of `DockerException`. Put the specific `except` first, the general one after. A general one first would swallow everything.

### 2.3 Doubt: "Is ContainerStartFailed an already existing error?"
No. It is a name we invented. Built-ins are things like `ValueError`; docker-py has its own in `docker.errors`. You create ours with:
```python
class ContainerStartFailed(Exception):
    pass
```
`Exception` in the brackets means "a kind of Exception", which is what lets you `raise` and `except` it. The name used in `raise` must match the class name exactly. `ContainerStartfail` and `ContainerStartFailed` are unrelated names to Python.

### 2.4 Doubt: how to carry the actual error message
Use an f-string with the caught exception, and chain with `from`:
```python
except docker.errors.APIError as e:
    raise ContainerStartFailed(f"Could not start '{container_name}': {e}") from e
```
- `as e` binds the exception to the name `e`.
- `{e}` inside an f-string turns it into text (Docker's message).
- The `f` before the quote is required, otherwise the braces print literally.
- The caller reads it with `except ContainerStartFailed as err: print(err)`.
- `err.__cause__` gives the original docker exception.

### 2.5 Doubt: why `from e`?
It attaches the original error as the cause. Without it, Python labels the traceback "During handling of the above exception, another exception occurred" (looks like an accident). With it, the traceback says "The above exception was the direct cause of the following exception" (intentional). The message text is already copied by `{e}`, but the text copy does not give you the exception object, so `__cause__` stays `None` without `from e`. It is optional. It is a good habit in translation layers, cheap to add.

Rules:
- `from e` only exists inside an `except ... as e` block. Using it outside gives `NameError`.
- When there is no original error (the "already exists" check), write a plain `raise` with no `from`.
- `from {e}` is a bug: the braces make a set, and `raise ... from` needs an exception, so you get `TypeError: exception causes must derive from BaseException`. Braces belong only inside f-strings.

### 2.6 Bug pattern that hit us repeatedly: names that only fail on the failure path
Python resolves names only when a line executes. So these load fine and crash exactly when the error happens:
- `except APIError` instead of `except docker.errors.APIError` (`NameError`).
- `docker.errors.ContainerNotFound` does not exist, the real class is `docker.errors.NotFound`. Python evaluates the `except` expression only when an exception occurs. Check with `dir(docker.errors)`.
- Raising an undefined class like `StatusCheckFailed`, `ConatinerDoesNotExist`.
- `as err` in the except line but `{e}` or `from e` in the body (`NameError`, or `UnboundLocalError`).
- Lesson: test every failure path at least once, because these bugs stay invisible until then.

### 2.7 Doubt: `UnboundLocalError: cannot access local variable 'e'`
```python
except ImageNotAvailable as err:
    raise ContainerStartFailed(f"...{e}") from e
```
The name after `as` is the only name that exists inside that block. `e` was assigned elsewhere in the same function, so Python treated it as a local variable with no value on this path. Use the same name on both sides.

### 2.8 Doubt: "if an error occurs it crashes, so why didn't `ensure_image(image_tag)` crash?"
A `raise` only fires if execution reaches it. `ensure_image` has three paths:

| Situation | Result |
|---|---|
| Image is local | `get()` succeeds, returns, no error |
| Not local, pull works | returns, no error |
| Not local, pull fails | `raise` runs, error escapes |

Your tests only exercised path 1. With `hello-world:thankan` (path 3) it crashed with a raw `docker.errors.NotFound`, because nothing on the route up matched it. That exposed the leak and led to `ImageNotAvailable`.

### 2.9 Reading a long traceback
Tracebacks chain: "During handling of the above exception, another exception occurred" separates them in order of happening. For `hello-world:thankan`: `get()` failed with `ImageNotFound` (expected, your `except` caught it), then `pull()` failed with `NotFound`, then our `ImageNotAvailable` was raised. Only the last block is the real problem. Read each block as one failure.

### 2.10 Doubt: "does the error propagate down? does except need to be in the same try?"
It propagates **up**, from the function where it happened to its caller, then that caller's caller, until something catches it or the program dies. (The traceback prints in call order, which makes it feel like "down".)

Python's rule:
1. Error raised at a line.
2. Is that line inside a `try` with a matching `except` in the current function? If yes, it runs.
3. If not, the current function ends immediately and the check repeats in the caller, at the line of the call.
4. No match anywhere: crash with traceback.

So `except` does not need to be in the same `try` or the same function. Type must match (or be a subclass). Code after the error line is skipped, which is why `run()` is never reached when the image check fails.

### 2.11 Doubt: "find_container has no `raise`, how does the error propagate?"
It does not, for `NotFound`. Two situations:
- **Caught and handled:** `except NotFound: return None` stops the exception. The function ends normally and returns `None`. No `raise` needed. An exception only continues upward if nobody catches it, or you deliberately `raise` inside the `except`.
- **Not caught:** an exception type that no `except` matches escapes upward untouched.

`find_container` outcomes:

| What happens in `get()` | Result |
|---|---|
| container exists | returns it |
| `NotFound` | caught, returns `None` |
| other `APIError` | caught, raises `FetchContainerError` |
| non-`APIError` (e.g. `DockerException`, daemon down) | not caught, escapes as is |

Your decision: leave the last row as is, since this is not production code. A dead daemon crashing loudly is acceptable.

### 2.12 Design choice: "expected answer" vs "failure"
"Container not found" is an expected answer for `find_container`, so it becomes a return value (`None`), not an exception. When you tried making it raise, every fresh `start_container` would have failed on the first check (a new name is the happy case). Rule: if the caller treats the situation as normal, return a value. If it is a failure, raise.

### 2.13 When is a new exception class worth it?
Only if the caller reacts differently. `ImageNotAvailable` (bad tag) vs `ContainerStartFailed` (host problem) are different reactions. `FetchContainerError` vs `ContainerStartFailed` inside `start_container` is immediately converted, so it adds a layer without information. Don't build an exception zoo.

## 3. ensure_image

```
get() works          -> return it
get() ImageNotFound  -> pull()
pull() fails         -> raise ImageNotAvailable (from e)
```
- Test calls at module level (`ensure_image("hello-world")` bare) run on every import. Put tests under `if __name__ == "__main__":`.
- Always pass explicit tags. Older docker-py versions pull every tag when none is given.
- Your two `except` branches in `ensure_image` now do the same thing, so one `except docker.errors.APIError as e` would cover both (optional).

## 4. start_container

### 4.1 Final order of checks (cheapest first)
1. Name taken? (`find_container`, local lookup)
2. Image available? (`ensure_image`, may hit the network)
3. `run()` (the risky call)

Name check first avoids pulling a big image only to learn the name is taken.

### 4.2 Doubt: why does the string vs Image object matter?
`ensure_image` returns an `Image` object. `run()` accepts either that object or a string, but:
- Pass the **string** `"hello-world:latest"`: container records `Config.Image = hello-world:latest`.
- Pass the **object**: docker-py swaps it for the image ID, container records `sha256:d773...`.

Your experiment confirmed it exactly. For Kadavu we want to ask a container "which version are you?" and get a readable tag, so pass the original string and call `ensure_image` only for its side effect.

### 4.3 Doubt: "`imageo = ensure_image(image)` then pass `imageo`, why won't it work?"
It runs, but records the sha256 ID instead of the tag (above).

### 4.4 Doubt: `ensure_image(image).tag`
`.tag` does not exist (`AttributeError`). The attribute is `.tags`, a **list** (an image can carry several tags), so `.tags[0]` may not be the one you asked for. You already have the string you want, so use it.

### 4.5 Doubt: "how is the image we pass a string? it is also an image object right?"
Two different things share the word "image":

| Thing | Type | Example |
|---|---|---|
| The reference you pass in | `str` | `"hello-world:latest"` |
| What `client.images.get(...)` returns | `Image` object | `<Image: 'hello-world:latest'>` |

The string is a label used to ask for the object. `run()` accepts both, which is what causes the confusion.

### 4.6 Naming: `image_tag`
Better than `image`, since it says "string reference". Python does not care what you call a parameter, but use it consistently inside the function. `image=` on the left of `run(image=image_tag, ...)` is docker-py's own keyword and cannot be renamed (your first version failed with `image_tag=`). Renaming a parameter breaks callers that pass it by keyword.

### 4.7 Doubt: "why try/except in the test loop if it is already inside the function?"
Inside the function, `except` **translates**: it catches the docker error and raises ours. The error keeps travelling up. The caller decides what to do. Without the loop's `try/except`, case 2 would crash the whole script and case 3 would never run. In real Kadavu the deploy code is the caller: it will catch `ContainerStartFailed`, mark the deploy failed, and clean up. The outer `except` names `ContainerStartFailed`, not `docker.errors.APIError`, which shows the translation paying off.

### 4.8 Doubt: "what if kadavu-net does not exist?" and the half-created container
Result of your test:
```
404 Client Error ... /containers/d9264801.../start: Not Found
("failed to set up container networking: network thankan not found")
```
How we proved the half-container exists:
- URL ends in `/start`, and contains a container ID. An ID exists only after creation.
- `run()` is create then start (like `docker create` then `docker start`). Nothing rolls back step 1 if step 2 fails.
- `docker ps -a` showed `t6` and `t5` in **Created** state.

Doubt: "so docker create doesn't need a network?" It accepts the network name but, in your Docker version (API v1.52), does not verify it. It only records it. Networking is set up at start, so the missing network is discovered there. Older versions rejected it at create time.

Consequence: the failed start leaves a `Created` container holding the name, so a retry fails with "already exists". Fix: in the `except` around `run()`, call `stop_and_remove(container_name)` before raising `ContainerStartFailed`. We confirmed it works: after the fix `t6` no longer appears in `docker ps -a`.

Doubt: "are we replacing the old container with the new one?" No. The cleanup targets only the half-made container we just tried to create. The name check at the top guarantees no container with that name existed before `run()`, so nothing old can be hit. In blue-green, a failed `green` is removed so the name can be reused, and `blue` is never touched.

Design decision on the network: a missing `kadavu-net` should fail loudly in `start_container`, and the network should be created once at Kadavu startup by a separate function (otherwise a typo silently creates a new network that Nginx cannot reach).

Open point: `stop_and_remove` inside the `except` can itself raise `CleanupFailed`. Which error should the caller see? Lean: the original start failure. This is not handled yet.

## 5. Container states, ls vs ls -a, and "up and running"

### 5.1 Doubt: "why are containers in `ls -a` but not `ls`?"
`docker container ls` (same as `docker ps`) shows only **running** containers. `-a` shows all, including `Exited` and `Created`. Same in the SDK: `containers.list()` hides stopped ones, `list(all=True)` includes them. `containers.get(name)` has no such filter.

### 5.2 Doubt: "how to make the container up and running? I thought `run()` already starts it"
`run()` does start it. `hello-world` prints a message and exits in under a second, so it ends up `Exited (0)`. A container lives exactly as long as its main process:

| Image | Main process | Stays up? |
|---|---|---|
| `hello-world` | prints, exits | No |
| `nginx:1.27` | web server | Yes |
| `sample-app:1.0` | uvicorn | Yes |

Use `sample-app:1.0` for tests that need `running`. "Running" is not "healthy" (Stage 3).

### 5.3 Doubt: "why `created` for t5, shouldn't it be exited?"
`t5` never ran. The start failed before the process launched, so it never had anything to finish. `exited` is only reachable after running.

| Container | What happened | Status |
|---|---|---|
| `t1`, `t4` (hello-world) | ran and finished | `exited` |
| `t5`, `t6` (bad network) | create ok, start failed | `created` |

### 5.4 Exit codes lie in some states
`ExitCode` was `0` for running and created containers, and `128` for a never-started one. These are placeholders, not real results. Only trust the exit code when status is `exited`, and return `None` otherwise.

## 6. stop_and_remove

- Look up with `find_container`, then `container.stop()` (graceful: SIGTERM, then SIGKILL after the timeout), then `container.remove()`.
- **Idempotent:** missing container returns quietly (`False`), so a retry after a crash is safe. `True` means "I removed something", `False` means "it was already gone".
- Doubt: "keep stop and remove separate for clearer messages?" Yes, fine. The only cost is a few lines. The caller still sees one `CleanupFailed`.
- Doubt: "ContainerDoesNotExist not needed, missing counts as success, are you sure?" Yes: the goal is "no container with this name exists afterwards", and the leftover fix depends on it. If `run()` failed before creating anything, the cleanup must not raise on top of the original error. The caveat: if a caller needs to know whether it removed something, the `True/False` return covers that.
- "Missing is quiet, but can't even look is loud": a real daemon failure in `find_container` becomes `CleanupFailed`.
- Tested: `stop()` works on a `Created` container (`t5` was removed and recreated without error).

## 7. get_status

- Return a dict with the same keys in every case: `container_name`, `status`, `exit_code`. Missing container gives `status "not_found"`, `exit_code None`.
- Bug seen: `container.status()` raised `TypeError: 'str' object is not callable`. `status` is an **attribute** (string), `stop()` is a **method**. Parentheses only for calls.
- It must `return` the dict, not `print` it.
- Doubt: "find_container already fetches fresh, why `reload()`?" Right: `get()` does a fresh inspect each time, so reading `.status` immediately needs no `reload()`. The rule is about how long you **hold** the object:

| Situation | Need `reload()`? |
|---|---|
| fetched with `get()`, read immediately | No |
| held a while, or after `stop()`/`start()` on it | Yes |
| got it from `run()` or `list()`, read later | Yes |

- Doubt: "does `find_container` give not found for never-created or stopped containers?" Only for never created or removed. Running, created, exited, paused are all found.
- Doubt: "why no error for `status` or `attrs`?" They make no API call. `get()` made one inspect request and stored the JSON inside the object, so `status` just reads a stored value and `attrs[...]` is an ordinary dictionary lookup. Rule: parentheses plus talking to Docker (`get`, `stop`, `remove`, `reload`, `exec_run`) can raise `APIError`; plain attribute reads cannot. A wrong key would give `KeyError`, which is your typo to fix, not something to catch. So the `try/except APIError` around those reads was dead code.
- `StatusCheckFailed` was used but never defined: define it or let `FetchContainerError` pass through (equally fine, since the caller would not react differently).
- Final output matched predictions: `exited` with code 0, `created` with `None`, `running` with `None`, `not_found` with `None`.

## 8. reload_nginx

Order is non-negotiable: `nginx -t`, check exit code, only then `nginx -s reload`, check that exit code too.

- Check `exit_code != 0` for failure, not `== 1`. Other codes (2, 126, 137) would otherwise fall through and the function would return `None` as if it worked.
- Missing proxy must raise (opposite of `stop_and_remove`, where missing is success).
- Nesting hid bugs (`else if` is `elif`, inner `try` without `except`). Flatter structure: look up, raise if `None`, run test, check, run reload, check.
- Two exceptions: `NginxConfigInvalid` (our generated config is bad, abort the deploy, keep blue live) vs `ReloadNginxFailed` (infrastructure trouble). Different reactions, so two classes is justified.
- Your two crashes during testing were your own typos: `reload_nginx(kadavu_proxy)` without quotes gave `NameError` (it is a string), and `"kadavu_proxy"` with an underscore gave `ReloadNginxFailed ... does not exist` because the container is `kadavu-proxy` with a hyphen. The second one was the function working correctly.
- Tested results:
  - Valid config: Nginx logs showed `signal 1 (SIGHUP) received, reconfiguring`, new workers started, old ones "gracefully shutting down" and exiting with code 0. That is the Stage 1 reload sequence triggered from Python.
  - Broken config: `NginxConfigInvalid ... host not found in upstream "gray"`. This is the B14 gotcha from Stage 1 (the named container must exist before validating).
  - Missing proxy: `ReloadNginxFailed`.
- `exec_run` includes stderr in `.output` by default, so the nginx error text reaches the exception message.
- Remaining dead code: the unreachable `return False` at the bottom and the redundant `elif ...==0` branches.
- To fully prove the guarantee: no new SIGHUP line in `docker logs` for the failed attempt, and `curl localhost:8080` still works while the config is broken.

## 9. stream_logs and generators

- Doubt: "why `yield` instead of `print`?" A function that prints is stuck with printing. Kadavu will want logs shown in a terminal, sent to a web page, saved to a file, or searched for "error". `yield` hands each chunk to the caller, who decides. You met it in your notes with `get_numbers()`.
- Doubt: "when does the body run?" A function containing `yield` is a generator. Calling it does not run the body, it only builds a generator object. The body starts running on the first loop step. So for a missing container, the `raise` fires at the `for` line, not at the call line. Example:
```python
g = check(None)   # nothing raised here
for item in g:    # error appears HERE
```
- Therefore the `try/except StreamLogsFailed` must surround the **loop**, not only the call.
- `logs()` returns bytes, so `.decode()` each chunk.
- `follow=True` on a running container never ends (stop with Ctrl+C). Wire the parameter through (`follow=follow`), do not hardcode it.
- `stream=True` makes `logs()` return an iterator immediately, so a daemon error mid-stream would escape the `try` around `logs()`. Acceptable here.
- The big wall of text you pasted was the `kadavu-proxy` history: curl requests, Sonarr 404s from your other containers hitting port 8080, and the SIGHUP reload blocks. `container.logs(tail=50)` limits it if needed.
- Typos that stopped the file from loading: `yeild` (it is `yield`), missing comma in `print(log "\n")`, no parameter on `def stream_logs()`, wrong exception class copied from `reload_nginx`, and the "does not exist" raise sitting where it always ran.

## 10. Test-script lessons

- Print return values, otherwise `stop_and_remove` printing "success" hides whether it removed something or not.
- Wrap each test call in its own `try/except` so one failure does not hide the others, and print `type(e).__name__` to see which of your exceptions fired.
- Don't run a loop variable you never use (`net` in the status loop).
- Calling `get_status` and then `find_container(...).attrs` on a name that doesn't exist crashed with `'NoneType' object has no attribute 'attrs'`: your test code did not handle the `None` that `get_status` handled.
- Predict the output before every run. It is what made the half-created-container bug visible.

## 11. Pace decision

You said one function per five days was too slow. Agreed approach from there: I give the spec (purpose, expected behaviour, SDK methods, decisions), you write the code, run it once, and paste what breaks. No more edge-case reviews on style items.

## 12. Cleanup list before Stage 3

1. Rename `docker-ops.py` to `docker_ops.py`. A hyphen makes `import docker-ops` a syntax error, so `deploy.py` could not import it. This is the one real blocker.
2. Move the `__main__` test block into `scratch.py`.
3. Delete the dead `return False` and redundant `elif` lines in `reload_nginx`.
4. Remove leftover Docker objects: `docker rm -f t1 t4 t5 only-create exp-str exp-obj`.
5. Add the cleanup-failure policy to `start_container` (which error wins if `stop_and_remove` also fails).
6. Restore `nginx/default.conf` to point at `blue`, rerun `reload_nginx`, expect `True` and a fresh SIGHUP.

## 13. One-line takeaways

- Translate low-level errors into your own at each layer, and let callers decide.
- Errors travel up the call chain until a matching `except` catches them.
- Expected outcomes become return values, real failures become exceptions.
- Bugs in `except` branches only show when that path runs, so run every path.
- `run()` is create plus start, and a failed start leaves a half-made container.
- Pass the tag string to `run()`, not the `Image` object.
- Attributes are stored data, parentheses that talk to Docker can fail.
- Exit codes are meaningful only when status is `exited`.
- Test config before reloading, and never reload on failure.
- Generators run lazily, so wrap the loop, not just the call.

Stage 3 is health checks. The question I left you with: which library would make an HTTP request to `/health` from Python, and why can't you just call `localhost:8001` like with curl in Stage 0? Give me your answer when you're ready and we'll write the spec.