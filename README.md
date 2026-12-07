# Kadavu

A zero-downtime blue-green deployment manager for containerized services.

## Sample App

\`sample-app/\` is a lightweight FastAPI service used to test multi-version deployments and automated health checks:
- \`GET /\` — Returns the running app version (e.g., \`{"version": "1.0"}\`).
- \`GET /health\` — Returns HTTP \`200\` when healthy or \`500\` to simulate a failed release.

### Quick Start (Docker)
\`\`\`bash
cd sample-app
docker build -t sample-app:1.0 .
docker run -d --name app1 -p 8001:8000 sample-app:1.0
\`\`\`