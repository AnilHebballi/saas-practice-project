pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'Source code checked out successfully'
            }
        }

        stage('Validate Project') {
            steps {
                sh '''
                    test -f backend/app.py
                    test -f backend/Dockerfile
                    test -f frontend/index.html
                    test -f compose.yaml
                    echo "All required project files exist"
                '''
            }
        }

        stage('Git Verification') {
            steps {
                sh 'git rev-parse --short HEAD'
            }
        }
    }
}
