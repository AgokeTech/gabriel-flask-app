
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
                echo 'Deploying Flask application with rollback protection'

                sh '''
                    set -eu

                    IMAGE="gabriel-flask-app:latest"
                    CONTAINER="gabriel-flask-container"
                    ROLLBACK_IMAGE="gabriel-flask-app:rollback"

                    HAD_PREVIOUS=false

                    if docker container inspect "$CONTAINER" >/dev/null 2>&1; then
                        echo "Saving previous working image"

                        OLD_IMAGE_ID=$(docker inspect --format='{{.Image}}' "$CONTAINER")

                        docker tag "$OLD_IMAGE_ID" "$ROLLBACK_IMAGE"

                        HAD_PREVIOUS=true

                        docker rm -f "$CONTAINER"
                    fi

                    echo "Starting new application"

                    docker run -d \
                        --restart unless-stopped \
                        -p 5001:5001 \
                        --name "$CONTAINER" \
                        "$IMAGE"

                    echo "Checking application health"

                    HEALTHY=false

                    for attempt in $(seq 1 12); do
                        if curl -fsS http://localhost:5001/ >/dev/null; then
                            HEALTHY=true
                            break
                        fi

                        echo "Health check attempt $attempt failed. Waiting..."
                        sleep 5
                    done

                    if [ "$HEALTHY" = true ]; then
                        echo "SUCCESS: New application is healthy"
                        exit 0
                    fi

                    echo "ERROR: New application failed health checks"

                    docker rm -f "$CONTAINER" || true

                    if [ "$HAD_PREVIOUS" = true ]; then
                        echo "Rolling back to previous image"

                        docker run -d \
                            --restart unless-stopped \
                            -p 5001:5001 \
                            --name "$CONTAINER" \
                            "$ROLLBACK_IMAGE"

                        sleep 5

                        if curl -fsS http://localhost:5001/ >/dev/null; then
                            echo "ROLLBACK SUCCESSFUL: Previous application restored"
                        else
                            echo "CRITICAL: Previous application could not be verified"
                        fi
                    else
                        echo "No previous application available for rollback"
                    fi

                    exit 1
                '''
            }
        }
    }

    post {
        success {
            echo 'Flask application deployed and health check passed!'
        }

        failure {
            echo 'Deployment failed. Check the console output for rollback results.'
        }
    }
}
