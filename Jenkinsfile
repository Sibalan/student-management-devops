pipeline {
    agent any

    stages {

        stage('Checkout Code') {
            steps {
                git branch: 'main',
                    url: 'url: 'https://github.com/sivabalan/student-management-devops.git'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                docker build -t student_image .
                '''
            }
        }

        stage('Stop Old Container') {
            steps {
                sh '''
                docker stop student_app || true
                docker rm student_app || true
                '''
            }
        }

        stage('Run Flask App Container') {
            steps {
                sh '''
                docker run -d \
                  --network=host \
                  --name student_app \
                  student_image
                '''
            }
        }
    }

    post {
        success {
            echo 'Student Management App Deployed Successfully!'
        }
        failure {
            echo 'Deployment Failed'
        }
    }
}
