#!/usr/bin/env bash
set -euo pipefail

# --------- EDIT THESE ----------
PI_USER=""                    # SSH user on Pi
PI_HOST=""         # Pi IP or hostname on LAN
SSH_PORT=22
IMAGE_NAME="led-controller"     # local image name
IMAGE_TAG="latest"
CONTAINER_NAME="led-controller"
REMOTE_DIR="/home/${PI_USER}"
HOST_PORT=8081                    # port on Pi to expose
CONTAINER_PORT=80               # port inside container
DOCKERFILE_DIR="."              # directory with your Dockerfile
# -------------------------------

TAR_NAME="${IMAGE_NAME}_${IMAGE_TAG}.tar"
LOCAL_TAR="/tmp/${TAR_NAME}"
REMOTE_TAR="${REMOTE_DIR}/${TAR_NAME}"

echo "➡️  Starting deploy: ${IMAGE_name:-}${IMAGE_NAME}:${IMAGE_TAG} -> ${PI_USER}@${PI_HOST}"

# 1) Ensure docker available locally
if ! command -v docker >/dev/null 2>&1; then
  echo "ERROR: docker CLI not found locally. Install Docker and retry."
  exit 1
fi

# 2) Detect local arch
LOCAL_ARCH="$(uname -m)"
echo "Local architecture: $LOCAL_ARCH"

# 3) Build image
# If local arch is not arm64, try buildx with QEMU to build linux/arm64 image
if [[ "$LOCAL_ARCH" != "aarch64" && "$LOCAL_ARCH" != "arm64" ]]; then
  echo "⟳ Building multi-arch image for linux/arm64 using docker buildx..."
  # ensure buildx builder exists and binfmt registered
  if ! docker buildx ls | grep -q "default"; then
    docker buildx create --name mybuilder --use || true
  else
    docker buildx use mybuilder 2>/dev/null || true
  fi

  # register qemu handlers (idempotent)
  echo "🔧 Installing binfmt/qemu handlers (may require privileged Docker)"
  docker run --rm --privileged tonistiigi/binfmt:latest --install all || true

  # Build for arm64 and load into local docker (requires buildx with --load)
  if docker buildx build --platform linux/arm64 -t "${IMAGE_NAME}:${IMAGE_TAG}" --load "${DOCKERFILE_DIR}"; then
    echo "✅ Built image for linux/arm64 and loaded to local Docker"
  else
    echo "❗ buildx failed to create linux/arm64 image. Trying plain docker build (may NOT run on Pi)."
    docker build -t "${IMAGE_NAME}:${IMAGE_TAG}" "${DOCKERFILE_DIR}"
  fi
else
  echo "⟳ Local is arm64; building normal docker image..."
  docker build -t "${IMAGE_NAME}:${IMAGE_TAG}" "${DOCKERFILE_DIR}"
fi

# 4) Save image to tar
echo "💾 Saving Docker image to ${LOCAL_TAR}..."
docker save "${IMAGE_NAME}:${IMAGE_TAG}" -o "${LOCAL_TAR}"

# 5) Copy to Pi
echo "📤 Copying ${LOCAL_TAR} -> ${PI_USER}@${PI_HOST}:${REMOTE_DIR}"
scp -P "${SSH_PORT}" "${LOCAL_TAR}" "${PI_USER}@${PI_HOST}:${REMOTE_DIR}"

# 6) SSH to Pi: load image, stop old container, run new container, cleanup
SSH_CMD=$(cat <<EOF
set -e
echo "🔁 Loading image from ${REMOTE_TAR}..."
if [ ! -f "${REMOTE_TAR}" ]; then
  echo "ERROR: file not found: ${REMOTE_TAR}" >&2
  exit 2
fi

# Use sudo if docker requires it; adjust below if your user is in docker group
DOCKER_CMD="docker"

sudo \$DOCKER_CMD load -i "${REMOTE_TAR}"

echo "🗑️ Stopping existing container (if any) and removing..."
sudo \$DOCKER_CMD rm -f "${CONTAINER_NAME}" 2>/dev/null || true

echo "▶️ Running new container..."
# adjust -p mapping and environment/volumes as needed
sudo \$DOCKER_CMD run -d --name "${CONTAINER_NAME}" -p ${HOST_PORT}:${CONTAINER_PORT} --restart unless-stopped "${IMAGE_NAME}:${IMAGE_TAG}"

echo "🧹 Cleaning up tar on Pi..."
rm -f "${REMOTE_TAR}"

echo "✅ Deployed ${IMAGE_NAME}:${IMAGE_TAG} and running as ${CONTAINER_NAME}"
EOF
)

echo "🔐 SSHing to Pi to load and run container..."
ssh -p "${SSH_PORT}" "${PI_USER}@${PI_HOST}" "${SSH_CMD}"

# 7) local cleanup
rm -f "${LOCAL_TAR}"

echo "🎉 Deploy complete!"