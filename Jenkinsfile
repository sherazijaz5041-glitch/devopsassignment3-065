pipeline {
    agent {
        label 'fa23-bse-065-linux'
    }

    environment {
        VENV_DIR = '.venv'
        RESULTS_FILE = 'results.json'
        REPORT_FILE = 'ci-report.json'
        REPORT_RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "============================================"
                    echo "Student       : M. Sheraz Ijaz (FA23-BSE-065)"
                    echo "Job Name      : ${JOB_NAME}"
                    echo "Build Number  : ${BUILD_NUMBER}"
                    echo "Agent Name    : ${NODE_NAME}"
                    echo "Workspace     : ${WORKSPACE}"
                    echo "Git Commit    : ${GIT_COMMIT}"
                    echo "============================================"
                    python3 --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv ${VENV_DIR}
                    . ${VENV_DIR}/bin/activate
                    pip install --quiet --upgrade pip
                    pip install --quiet -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        . ${VENV_DIR}/bin/activate
                        python test_portal.py
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . ${VENV_DIR}/bin/activate
                    python generate_report.py
                    echo "--- Generated ci-report.json ---"
                    cat ${REPORT_FILE}
                    echo ""
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'results.json, ci-report.json', fingerprint: true, allowEmptyArchive: false
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    echo "Sending ${REPORT_FILE} to ${REPORT_RECEIVER_URL} ..."
                    HTTP_RESPONSE=$(curl -sS -w "\nHTTP_STATUS:%{http_code}" -X POST \
                        -H "Content-Type: application/json" \
                        --data-binary @${REPORT_FILE} \
                        ${REPORT_RECEIVER_URL})
                    echo "${HTTP_RESPONSE}"
                    echo "${HTTP_RESPONSE}" | grep -q "HTTP_STATUS:200"
                '''
            }
        }
    }

    post {
        always {
            echo "Pipeline finished with result: ${currentBuild.currentResult} on agent ${env.NODE_NAME}"
        }
    }
}
