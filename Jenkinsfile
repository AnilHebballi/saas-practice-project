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
                    -t saas-backend:v1 \
                    ./backend
                '''
            }
        }

        stage('Verify Docker Image') {
            steps {
                sh 'docker image inspect saas-backend:v1'
                sh 'docker images saas-backend'
            }
        }
    }
}
