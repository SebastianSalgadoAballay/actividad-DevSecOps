pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    stages {
        stage('Build') {
            steps {
                echo 'ETAPA 1: BUILD'

                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                    .venv/bin/python -m py_compile hola.py app.py
                '''
            }
        }

        stage('Test') {
            steps {
                echo 'ETAPA 2: TEST'
                sh '.venv/bin/python -m unittest discover -v'
            }
        }

        stage('Analyze') {
            steps {
                echo 'ETAPA 3: SONARQUBE'

                script {
                    def scannerHome = tool 'SonarScanner-DSO'

                    withSonarQubeEnv('SonarQube-DSO') {
                        sh "${scannerHome}/bin/sonar-scanner"
                    }
                }
            }
        }

        stage('Deploy') {
            steps {
                echo 'ETAPA 4: VERIFICAR DESPLIEGUE'

                sh '''
                    python3 -c "import urllib.request; print(urllib.request.urlopen('http://flask-dso:5000/hello?name=TEST').read().decode())"
                '''
            }
        }

        stage('Security Test') {
            steps {
                echo 'ETAPA 5: DEPENDENCY-CHECK Y ZAP'

                sh 'mkdir -p reportes-seguridad'

                dependencyCheck(
                    odcInstallation: 'Dependency-Check-DSO',
                    nvdCredentialsId: 'nvd-api-key',
                    additionalArguments: '--scan requirements.txt --format ALL --out reportes-seguridad'
                )

                dependencyCheckPublisher(
                    pattern: 'reportes-seguridad/dependency-check-report.xml'
                )

                withCredentials([
                    string(
                        credentialsId: 'zap-api-key',
                        variable: 'ZAP_API_KEY'
                    )
                ]) {
                    timeout(time: 15, unit: 'MINUTES') {
                        sh 'python3 zap_scan.py'
                    }
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts(
                artifacts: 'reportes-seguridad/**',
                allowEmptyArchive: true
            )
        }

        success {
            echo 'PIPELINE COMPLETADO CORRECTAMENTE'
        }

        failure {
            echo 'ERROR EN EL PIPELINE'
        }
    }
}
