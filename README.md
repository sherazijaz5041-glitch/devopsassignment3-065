# CSC418 DevOps Assignment 3 — Assignment Submission Portal CI with Jenkins

- **Student Name:** M. Sheraz Ijaz
- **Registration No:** FA23-BSE-065
- **Course:** CSC418 — DevOps for Cloud Computing
- **Institution:** COMSATS University Islamabad, Attock Campus
- **Repository:** https://github.com/sherazijaz5041-glitch/devopsassignment3-065

## Overview

This repository contains the Assignment Submission Portal, automated unit tests, local Flask CI report receiver, Docker Compose configuration for the Jenkins Controller-Agent architecture, and a declarative `Jenkinsfile`.

## Unique Resource Naming Convention (`fa23-bse-065`)

| Component | Name |
| --- | --- |
| Jenkins Controller container | `fa23-bse-065-jenkins-controller` |
| Jenkins Agent container | `fa23-bse-065-jenkins-agent` |
| Jenkins Agent node name | `fa23-bse-065-linux` |
| Jenkins Agent label | `fa23-bse-065-linux` |
| Jenkins Pipeline job | `fa23-bse-065-assignment-pipeline` |
| Controller volume | `fa23-bse-065-jenkins-home` |
| Agent workspace volume | `fa23-bse-065-agent-workspace` |
| Docker network | `fa23-bse-065-jenkins-network` |

## 1. Run the Assignment Submission Portal Locally

```powershell
python -m pip install -r requirements.txt
python portal.py
```

Open `http://127.0.0.1:5000` in your browser. Submit a valid entry (Name, Registration Number like `FA23-BSE-065`, Assignment Title, and `http://` or `https://` URL). Invalid URLs or missing registration numbers are rejected and not saved to SQLite.

## 2. Run Automated Tests Locally

```powershell
python test_portal.py
```

This runs all 3 required tests and writes actual results to `results.json`.

## 3. Start the Local Flask Report Receiver (Outside Docker)

Start the receiver on the host machine **before** triggering the Jenkins pipeline:

```powershell
python report_receiver.py
```

It binds to `0.0.0.0:5001` and accepts `POST /report`. The Jenkins Agent sends `ci-report.json` to `http://host.docker.internal:5001/report`. Received reports are saved in `received_reports/`.

## 4. Deploy Jenkins Controller & Agent with Docker Compose

1. Start the Controller first (port `9090` is mapped to `8080` inside the container):
   ```powershell
   docker compose up -d controller
   ```
2. Complete initial setup at `http://localhost:9090`.
3. Under **Manage Jenkins -> Nodes -> Built-In Node -> Configure**, set **Number of executors** to `0`.
4. Create a permanent agent named `fa23-bse-065-linux` with label `fa23-bse-065-linux`, remote root `/home/jenkins/agent`, and **Launch agent by connecting it to the controller** (WebSocket enabled).
5. Save the generated agent secret in a `.env` file as `JENKINS_AGENT_SECRET=<secret>` (never commit `.env`).
6. Build and start the Agent:
   ```powershell
   docker compose up -d --build agent
   ```

## 5. Pipeline Job (`fa23-bse-065-assignment-pipeline`)

- Type: **Pipeline** -> **Pipeline script from SCM** (Git)
- Repository URL: `https://github.com/sherazijaz5041-glitch/devopsassignment3-065.git`
- Branch: `*/main`
- Script Path: `Jenkinsfile`
- Build Trigger: **Poll SCM** (`* * * * *`)

### Pipeline Stages

1. **Checkout**: Pulls the revision from GitHub.
2. **Environment Check**: Prints job name, build number, agent name, workspace, and Python version.
3. **Install Dependencies**: Creates `.venv` and installs `requirements.txt`.
4. **Test**: Runs `test_portal.py` with `catchError` so failed tests mark the build `FAILURE` while still archiving and sending the report.
5. **Generate Report**: Creates `ci-report.json` from `results.json`.
6. **Archive Artifacts**: Archives `results.json` and `ci-report.json` with fingerprints.
7. **Send Report**: POSTs `ci-report.json` to `http://host.docker.internal:5001/report`.

## 6. Resource Monitoring & Agent Queueing Demo

```powershell
# Monitor CPU and memory limits/usage
docker stats --no-stream fa23-bse-065-jenkins-controller fa23-bse-065-jenkins-agent

# Stop agent to verify queueing
docker compose stop agent

# Restart agent to verify queued build executes automatically
docker compose start agent
```
