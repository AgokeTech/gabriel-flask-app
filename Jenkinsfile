
pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                echo 'Retrieving Flask application from GitHub'
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building Flask Docker image'
                sh 'docker build -t gabriel-flask-app:latest .'
            }
        }

        stage('Verify Docker Image') {
            steps {
                echo 'Verifying Docker image'
                sh 'docker image inspect gabriel-flask-app:latest'
            }
        }

        stage('Deploy and Health Check') {
            steps {
                echo 'Deploying with automatic rollback protection'

                sh '''
                    set -eu

                    IMAGE="gabriel-flask-app:latest"
                    CONTAINER="gabriel-flask-container"
                    ROLLBACK_IMAGE="gabriel-flask-app:rollback"

                    HAD_PREVIOUS=false

                    echo "Checking existing application"

                    if docker container inspect "$CONTAINER" >/dev/null 2>&1; then

                        echo "Existing container found"

                        OLD_IMAGE_ID=$(docker inspect --format='{{.Image}}' "$CONTAINER")

                        if docker image inspect "$OLD_IMAGE_ID" >/dev/null 2>&1; then

                            echo "Preserving currently running image"
                            docker tag "$OLD_IMAGE_ID" "$ROLLBACK_IMAGE"

                        elif docker image inspect "$ROLLBACK_IMAGE" >/dev/null 2>&1; then

                            echo "Using existing rollback image"

                        else

                            echo "ERROR: No previous image is available"
                            echo "Existing application will be left untouched"
                            exit 1

                        fi

                        HAD_PREVIOUS=true

                        echo "Removing previous container"

                        if ! docker rm -f "$CONTAINER"; then
                            echo "ERROR: Could not remove previous container"
                            exit 1
                        fi

                    elif docker image inspect "$ROLLBACK_IMAGE" >/dev/null 2>&1; then

                        echo "No running container found"
                        echo "A rollback image is available"
                        HAD_PREVIOUS=true

                    else

                        echo "No previous application found"
                        echo "This appears to be the initial deployment"

                    fi

                    rollback_previous() {

                        echo "Removing failed deployment container"
                        docker rm -f "$CONTAINER" >/dev/null 2>&1 || true

                        if [ "$HAD_PREVIOUS" != true ]; then
                            echo "No previous application is available for rollback"
                            return 1
                        fi

                        if ! docker image inspect "$ROLLBACK_IMAGE" >/dev/null 2>&1; then
                            echo "CRITICAL: Rollback image is unavailable"
                            return 1
                        fi

                        echo "Starting previous application"

                        if ! docker run -d \
                            --restart unless-stopped \
                            -p 5001:5001 \
                            --name "$CONTAINER" \
                            "$ROLLBACK_IMAGE"; then

                            echo "CRITICAL: Previous application failed to start"
                            docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
                            return 1

                        fi

                        echo "Checking restored application health"

                        for attempt in 1 2 3 4 5 6; do

                            if curl -fsS --max-time 3 http://localhost:5001/ >/dev/null; then
                                echo "ROLLBACK SUCCESSFUL: Previous application is healthy"
                                return 0
                            fi

                            echo "Rollback health check attempt $attempt failed"
                            sleep 5

                        done

                        echo "CRITICAL: Restored application failed its health checks"
                        return 1
                    }

                    echo "Starting new application"

                    if ! docker run -d \
                        --restart unless-stopped \
                        -p 5001:5001 \
                        --name "$CONTAINER" \
                        "$IMAGE"; then

                        echo "ERROR: New application failed to start"

                        if rollback_previous; then
                            echo "Previous application successfully restored"
                        else
                            echo "CRITICAL: Automatic rollback was unsuccessful"
                        fi

                        exit 1
                    fi

                    echo "Checking new application health"

                    HEALTHY=false

                    for attempt in 1 2 3 4 5 6 7 8 9 10 11 12; do

                        if curl -fsS --max-time 3 http://localhost:5001/ >/dev/null; then

                            HEALTHY=true
                            echo "Application health check passed"
                            break

                        fi

                        echo "Health check attempt $attempt failed"
                        sleep 5

                    done

                    if [ "$HEALTHY" = true ]; then

                        echo "SUCCESS: New application is healthy"
                        exit 0

                    fi

                    echo "ERROR: New application failed its health checks"

                    if rollback_previous; then
                        echo "Previous application successfully restored"
                    else
                        echo "CRITICAL: Automatic rollback was unsuccessful"
                    fi

                    exit 1
                '''
            }
        }
    }

    post {

        success {
            echo 'Deployment successful. Health check passed!'
        }

        failure {
            echo 'Deployment failed. Check the console output for details.'
        }

    }
}
