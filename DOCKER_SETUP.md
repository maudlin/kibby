# Docker Setup for Kibby on WSL

Since you're running WSL and encountered the Docker integration issue, here's exactly what you need to do:

## Enable Docker Desktop WSL Integration

1. **Ensure Docker Desktop is running on Windows**
   - Look for the Docker whale icon in your Windows system tray
   - If not running, start Docker Desktop

2. **Enable WSL Integration**
   - Open Docker Desktop
   - Go to **Settings** (gear icon)
   - Click **Resources** → **WSL Integration**
   - Toggle **Enable integration with my default WSL distro**
   - Under **Enable integration with additional distros**, enable your Ubuntu distro
   - Click **Apply & Restart**

3. **Restart your WSL terminal**
   - Close this terminal completely
   - Open a new WSL terminal
   - Test: `docker --version`

## Verify Docker Access

```bash
# These should all work after setup:
docker --version
docker info
docker run hello-world
```

## Continue with Kibby Setup

Once Docker is working:

```bash
cd /home/mark/project/kibby

# Run setup again
./setup.sh

# When prompted, use your test docs:
# /home/mark/test-docs

# Start services
docker compose up -d

# Test it works
kibby health  # (if CLI was installed)
curl http://localhost:8765/health
```

## Alternative: Pure Linux Docker

If you prefer to run Docker directly in WSL (without Docker Desktop):

```bash
# Install Docker CE
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add your user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Test
docker --version
```

## Why WSL + Docker Desktop is Recommended

- **Better integration** with Windows
- **Shared resources** between Windows and WSL
- **Easy management** via Docker Desktop GUI
- **Automatic updates** and maintenance
- **Better performance** for most use cases

## Performance Notes

For optimal Kibby performance:
- Store your docs in WSL filesystem (`~/docs/`) 
- Avoid Windows paths (`/mnt/c/docs/`)
- This ensures fast file watching and indexing