pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'Source code retrieved from GitHub'
            }
        }

        stage('Validate Project') {
            steps {
                sh '''
                    test -f backend/app.py
                    test -f backend/Dockerfile
                    test -f frontend/index.html
                    test -f compose.yaml
                    echo "Project validation successful"
                '''
            }
        }

        stage('Git Verification') {
            steps {
                sh 'git rev-parse --short HEAD'
            }
        }

        stage('Application Health Check') {
            steps {
                sh '''
                    curl --fail --silent --show-error \
                    http://localhost:8085/api/health
                    echo "Application health check successful"
                '''
            }
        }
    }
}
