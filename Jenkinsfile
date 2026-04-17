pipeline {
    agent any

    parameters {
        choice(name: 'ENV', choices: ['demo'], description: 'Target environment')
        choice(name: 'BROWSER', choices: ['chromium', 'firefox', 'webkit'], description: 'Browser')
        choice(name: 'HEADLESS', choices: ['true', 'false'], description: 'Headless mode')
        string(name: 'WORKERS', defaultValue: '2', description: 'pytest-xdist worker count')
        string(name: 'TEST_PATH', defaultValue: 'tests', description: 'Test path or file')
        string(name: 'MARKER', defaultValue: '', description: 'Optional pytest marker')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Python') {
            steps {
                bat 'python -m pip install --upgrade pip'
                bat 'python -m pip install -r requirements.txt'
                bat 'python -m playwright install chromium firefox webkit'
            }
        }

        stage('Run Tests') {
            steps {
                script {
                    def markerArg = params.MARKER?.trim() ? "-m ${params.MARKER}" : ""
                    bat "pytest ${params.TEST_PATH} -n ${params.WORKERS} --ui-env ${params.ENV} --ui-browser ${params.BROWSER} --ui-headless ${params.HEADLESS} ${markerArg}"
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**, logs/**', allowEmptyArchive: true
        }
    }
}
