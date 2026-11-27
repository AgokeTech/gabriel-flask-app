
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

        stage('Deploy to EC2') {
            steps {
                echo 'Deploying Flask application'

                sh '''
                    docker rm -f gabriel-flask-container 2>/dev/null || true

                    docker run -d \
                        --restart unless-stopped \
                        -p 5001:5001 \
                        --name gabriel-flask-container \
                        gabriel-flask-app:latest
                '''
            }
        }
    }

    post {
        success {
            echo 'Flask application deployed successfully!'
        }

        failure {
            echo 'Pipeline failed. Check the console output.'
        }
    }
}
