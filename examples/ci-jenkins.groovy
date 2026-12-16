pipeline {
  agent any
  stages {
    stage('CronGuard') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
