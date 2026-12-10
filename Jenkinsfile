pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    triggers {
        githubPush()
    }

    stages {

        stage('1. Source Code Linting') {
            steps {
                deleteDir()
                checkout scm

                sh '''
                    mkdir -p reports

                    docker run --rm \
                    -v "$WORKSPACE:/app" \
                    -w /app python:3.12-slim \
                    sh -c "pip install flake8 && flake8 app.py tests/" \
                    > reports/lint-report.txt 2>&1 || {
                        cat reports/lint-report.txt
                        exit 1
                    }

                    cat reports/lint-report.txt
                    echo "Linting passed" >> reports/lint-report.txt
                '''
            }
        }

        stage('2. Build and Dependencies') {
            steps {
                sh '''
                    docker build -t student-app .

                    docker build -f Dockerfile.selenium \
                    -t student-selenium .
                '''
            }
        }

        stage('3. Docker Deployment') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'student-db-password',
                        variable: 'DB_PASSWORD'
                    ),
                    string(
                        credentialsId: 'student-db',
                        variable: 'MYSQL_ROOT_PASSWORD'
                    )
                ]) {
                    sh '''
                        set +x

                        docker rm -f student-app student-db || true

                        docker network inspect student-network \
                        >/dev/null 2>&1 || \
                        docker network create student-network

                        docker run -d \
                        --name student-db \
                        --network student-network \
                        -e MYSQL_ROOT_PASSWORD="$MYSQL_ROOT_PASSWORD" \
                        -e MYSQL_DATABASE=studentdb \
                        -e MYSQL_USER=studentuser \
                        -e MYSQL_PASSWORD="$DB_PASSWORD" \
                        -v student-data:/var/lib/mysql \
                        mysql:8.0

                        ready=0

                        for i in $(seq 1 60); do
                            if docker exec student-db sh -c \
                            'mysql -h 127.0.0.1 -u "$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "SELECT 1"' \
                            >/dev/null 2>&1; then
                                ready=1
                                break
                            fi
                            sleep 2
                        done

                        test "$ready" = 1

                        docker run -d \
                        --name student-app \
                        --network student-network \
                        -p 5000:5000 \
                        -e DB_HOST=student-db \
                        -e DB_USER=studentuser \
                        -e DB_PASSWORD="$DB_PASSWORD" \
                        -e DB_NAME=studentdb \
                        student-app

                        curl --retry 30 \
                        --retry-delay 2 \
                        --retry-all-errors \
                        --fail --output /dev/null http://localhost:5000

                        docker ps
                    '''
                }
            }
        }

        stage('4. Selenium Automated Testing') {
            steps {
                sh '''
                    mkdir -p reports

                    docker run --rm \
                    --user "$(id -u):$(id -g)" \
                    -e HOME=/tmp \
                    --network student-network \
                    -e APP_URL=http://student-app:5000 \
                    -v "$WORKSPACE/reports:/reports" \
                    student-selenium
                '''
            }
        }

        stage('5. Email Notification Preparation') {
            steps {
                echo 'Preparing email notification'
            }
        }
    }

    post {
        always {
            script {
                if (!fileExists('reports/report.xml')) {
                    sh 'mkdir -p reports'

                    writeFile file: 'reports/report.xml',
                    text: '''<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="Pipeline" tests="1" skipped="1">
    <testcase name="Selenium execution">
        <skipped message="Selenium report unavailable"/>
    </testcase>
</testsuite>'''
                }
            }

            junit 'reports/report.xml'

            archiveArtifacts artifacts: 'reports/*',
                             allowEmptyArchive: true

            emailext(
                to: '$DEFAULT_RECIPIENTS',
                subject: "Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult}",
                body: """
                    Student Management System

                    Build Number: ${env.BUILD_NUMBER}
                    Status: ${currentBuild.currentResult}
                    Build URL: ${env.BUILD_URL}

                    XML report is attached.
                """,
                attachmentsPattern: 'reports/report.xml'
            )
        }

        success {
            echo 'Pipeline completed successfully'
        }

        failure {
            echo 'Pipeline failed'
        }
    }
}
