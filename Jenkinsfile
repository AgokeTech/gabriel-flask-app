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
    }

    post {
        success {
            echo 'CI pipeline completed successfully!'
        }

        failure {
            echo 'CI pipeline failed. Check the console output.'
        }
    }
}
