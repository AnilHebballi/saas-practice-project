pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    environment {
        DOCKER_NETWORK = 'saas-platform_default'
        ENV_FILE = '/home/ubuntu/devops-learning/saas-platform/.env'
        NGINX_CONF = '/home/ubuntu/devops-learning/saas-platform/nginx-proxy/nginx.conf'
        GREEN_CONTAINER = "saas-backend-green-${BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Source code checked out from GitHub'
            }
        }

        stage('Validate Project') {
            steps {
                sh '''
                    set -eu
                    test -f backend/app.py
                    test -f backend/Dockerfile
                    test -f frontend/index.html
                    test -f compose.yaml
                    test -f nginx-proxy/nginx.conf

                    python3 -m py_compile backend/app.py

                    echo "Project validation successful"
                '''
            }
        }

        stage('Application Health Check') {
            steps {
                sh '''
                    curl --fail --silent --show-error \
                        http://localhost:8085/api/health
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                        -t saas-backend:${BUILD_NUMBER} \
                        ./backend
                '''
            }
        }

        stage('Deploy Green') {
            steps {
                sh '''
                    set -eu

                    docker rm -f "$GREEN_CONTAINER" 2>/dev/null || true

                    docker run -d \
                        --name "$GREEN_CONTAINER" \
                        --network "$DOCKER_NETWORK" \
                        --env-file "$ENV_FILE" \
                        -e APP_VERSION="build-${BUILD_NUMBER}" \
                        "saas-backend:${BUILD_NUMBER}"

                    echo "Green backend started: $GREEN_CONTAINER"
                '''
            }
        }

        stage('Verify Green') {
            steps {
                sh '''
                    set -eu

                    READY=false

                    for i in $(seq 1 15); do

                        if HEALTH=$(docker exec saas-nginx-proxy \
                            wget -qO- \
                            "http://${GREEN_CONTAINER}:8000/api/health"); then

                            if VERSION=$(docker exec saas-nginx-proxy \
                                wget -qO- \
                                "http://${GREEN_CONTAINER}:8000/api/version"); then

                                if echo "$HEALTH" | grep -q '"status": "healthy"' \
                                    && echo "$VERSION" | grep -Fq \
                                    "\\"version\\": \\"build-${BUILD_NUMBER}\\""; then

                                    READY=true
                                    break
                                fi
                            fi
                        fi

                        sleep 2
                    done

                    if [ "$READY" != "true" ]; then
                        echo "Green verification failed"
                        exit 1
                    fi

                    echo "Green health and version verified"
                    echo "$HEALTH"
                    echo "$VERSION"
                '''
            }
        }

        stage('Switch Traffic to Green') {
            steps {
                sh '''
                    set -eu

                    BACKUP="$WORKSPACE/nginx.conf.before"
                    cp "$NGINX_CONF" "$BACKUP"

                    PREVIOUS_UPSTREAM=$(awk '
                        /upstream saas_backend/ { inside=1; next }
                        inside && /server / {
                            gsub(/;/, "", $2)
                            print $2
                            exit
                        }
                    ' "$NGINX_CONF")

                    if [ -z "$PREVIOUS_UPSTREAM" ]; then
                        echo "Could not identify previous Nginx upstream"
                        exit 1
                    fi

                    echo "Previous backend: $PREVIOUS_UPSTREAM"
                    echo "New backend: $GREEN_CONTAINER:8000"

                    rollback_nginx() {
                        echo "Restoring previous Nginx configuration"
                        cp "$BACKUP" "$NGINX_CONF"
                        docker exec saas-nginx-proxy nginx -t
                        docker exec saas-nginx-proxy nginx -s reload
                    }

                    python3 - "$NGINX_CONF" "$GREEN_CONTAINER" <<'PY'
import pathlib
import re
import sys

path = pathlib.Path(sys.argv[1])
container = sys.argv[2]

content = path.read_text()

pattern = re.compile(
    r"(?m)^([ \\t]*server[ \\t]+)[^;]+:8000;[ \\t]*$"
)

updated, count = pattern.subn(
    lambda match: match.group(1) + container + ":8000;",
    content,
    count=1
)

if count != 1:
    print("Could not safely identify the Nginx upstream")
    sys.exit(1)

path.write_text(updated)
PY

                    if ! docker exec saas-nginx-proxy nginx -t; then
                        rollback_nginx
                        exit 1
                    fi

                    if ! docker exec saas-nginx-proxy nginx -s reload; then
                        rollback_nginx
                        exit 1
                    fi

                    SWITCHED=false

                    for i in $(seq 1 10); do
                        if VERSION=$(curl --fail --silent \
                            http://localhost:8086/api/version); then

                            if echo "$VERSION" | grep -Fq \
                                "\\"version\\": \\"build-${BUILD_NUMBER}\\""; then
                                SWITCHED=true
                                break
                            fi
                        fi

                        sleep 2
                    done

                    if [ "$SWITCHED" != "true" ]; then
                        echo "Traffic verification failed"
                        rollback_nginx
                        exit 1
                    fi

                    echo "Blue-Green deployment successful!"
                    echo "$VERSION"
                '''
            }
        }
    }
    post {
        unsuccessful {
            sh '''
                echo "Deployment unsuccessful. Cleaning up failed Green container..."
                docker rm -f "$GREEN_CONTAINER" 2>/dev/null || true
                echo "Cleanup completed. Existing backend remains untouched."
            '''
        }
    }
}
