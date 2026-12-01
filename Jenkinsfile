pipeline {
    agent any

    environment {
        DOCKERHUB_USER = 'seynabou002'
        FRONTEND_IMAGE = "${DOCKERHUB_USER}/fil-rouge-frontend"
        BACKEND_IMAGE  = "${DOCKERHUB_USER}/fil-rouge-backend"
        IMAGE_TAG      = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('1. Checkout') {
            steps {
                checkout scm
            }
        }

        stage('2. Préparation configuration') {
            steps {
                withCredentials([file(credentialsId: 'fil-rouge-env', variable: 'ENV_FILE_PATH')]) {
                    sh 'cp "$ENV_FILE_PATH" .env'
                }
            }
        }

        stage('3. Build des images') {
            steps {
                sh '''
                    docker build -t ${FRONTEND_IMAGE}:${IMAGE_TAG} -t ${FRONTEND_IMAGE}:latest ./frontend
                    docker build -t ${BACKEND_IMAGE}:${IMAGE_TAG} -t ${BACKEND_IMAGE}:latest ./backend
                '''
            }
        }

        stage('4. Déploiement Compose') {
            steps {
                sh 'docker compose -f compose.yaml up -d --build'
            }
        }

        stage('5. Smoke tests') {
            steps {
                sh '''
                    sleep 10
                    curl -fsS http://host.docker.internal:8080/ > /dev/null
                    curl -fsS http://host.docker.internal:5000/health > /dev/null
                '''
            }
        }

        stage('6. Push Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker push ${FRONTEND_IMAGE}:${IMAGE_TAG}
                        docker push ${FRONTEND_IMAGE}:latest
                        docker push ${BACKEND_IMAGE}:${IMAGE_TAG}
                        docker push ${BACKEND_IMAGE}:latest
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
            sh 'rm -f .env'
        }
        success {
            echo "SUCCES | Job: ${env.JOB_NAME} | Build: #${env.BUILD_NUMBER}"
            emailext(
                to: 'seynaboudiame96@gmail.com',
                subject: "[SUCCES] ${env.JOB_NAME} - Build #${env.BUILD_NUMBER}",
                body: "Le pipeline ${env.JOB_NAME} (Build #${env.BUILD_NUMBER}) s'est termine avec succes."
            )
        }
        failure {
            echo "ECHEC | Job: ${env.JOB_NAME} | Build: #${env.BUILD_NUMBER}"
            emailext(
                to: 'seynaboudiame96@gmail.com',
                subject: "[ECHEC] ${env.JOB_NAME} - Build #${env.BUILD_NUMBER}",
                body: "Le pipeline ${env.JOB_NAME} (Build #${env.BUILD_NUMBER}) a echoue. Consultez la console Jenkins."
            )
        }
    }
}
