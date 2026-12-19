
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
                    -t saas-backend:${BUILD_NUMBER} \
                    ./backend
                '''
            }
        }

        stage('Verify Docker Image') {
            steps {
                sh '''
                    docker image inspect saas-backend:${BUILD_NUMBER}
                    docker images saas-backend
                '''
            }
        }

        stage('Deploy Backend') {
            steps {
                sh '''
                    # Save currently deployed image for rollback

                    PREVIOUS_IMAGE=$(docker inspect saas-backend \
                    --format '{{.Config.Image}}')

                    echo "$PREVIOUS_IMAGE" > previous-image.txt

                    echo "Previous image: $PREVIOUS_IMAGE"

                    # Remove old container

                    docker rm -f saas-backend || true

                    # Deploy new container

                    docker run -d \
                    --name saas-backend \
                    --network saas-platform_default \
                    --env-file /home/ubuntu/devops-learning/saas-platform/.env \
                    -p 8001:8000 \
                    saas-backend:${BUILD_NUMBER}
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                script {

                    def health = sh(
                        script: '''
                            for i in $(seq 1 15); do

                                if curl --fail --silent \
                                    http://localhost:8001/api/health; then
                                    exit 0
                                fi

                                sleep 2
                            done

                            exit 1
                        ''',
                        returnStatus: true
                    )

                    if (health != 0) {

                        echo 'New deployment failed. Starting rollback.'

                        sh '''
                            PREVIOUS_IMAGE=$(cat previous-image.txt)

                            docker rm -f saas-backend || true

                            docker run -d \
                                --name saas-backend \
                                --network saas-platform_default \
                                --env-file /home/ubuntu/devops-learning/saas-platform/.env \
                                -p 8001:8000 \
                                "$PREVIOUS_IMAGE"

                            sleep 5

                            curl --fail http://localhost:8001/api/health
                        '''

                        error('Deployment failed. Previous version restored.')
                    }

                    echo 'Deployment successful!'
                }
            }
        }
    }
}
