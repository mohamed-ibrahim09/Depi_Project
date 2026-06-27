// =============================================================================
// DECLARATIVE JENKINSFILE — REGAPP CI/CD PIPELINE
// =============================================================================
// Responsible Role : CI-CD Engineer
// Description      : Full declarative pipeline replacing FreeStyle jobs.
//                    Stages: Checkout → Build → Test → Docker Build →
//                            Docker Push → Ansible Deploy → Post-notify
//
// SETUP STEPS:
//   1. In Jenkins → Manage Jenkins → Credentials, add:
//      a) dockerhub-credentials  (Username/Password, ID = "dockerhub-credentials")
//      b) ansible-ssh-key        (SSH Private Key,   ID = "ansible-ssh-key")
//   2. Install plugins: Pipeline, Docker Pipeline, SSH Agent, JUnit Publisher
//   3. Create a Pipeline job in Jenkins → point SCM to your GitHub repo
//   4. Set the following environment variables in Jenkins or update defaults below
// =============================================================================

pipeline {

    // ── Run on any available agent ──────────────────────────────────────────
    agent any

    // ── Tool versions (must match Jenkins Global Tool Configuration) ────────
    tools {
        maven 'Maven-3.8'   // Name as configured in Jenkins → Global Tool Config
        jdk   'JDK-11'      // Name as configured in Jenkins → Global Tool Config
    }

    // ── Pipeline-wide environment variables ─────────────────────────────────
    environment {
        // Docker Hub username (change to your Docker Hub account)
        DOCKER_HUB_USER = 'your-dockerhub-username'

        // Docker image name (will be tagged with BUILD_NUMBER automatically)
        IMAGE_NAME = 'regapp'

        // Full image tag:  e.g. youruser/regapp:42
        IMAGE_TAG = "${DOCKER_HUB_USER}/${IMAGE_NAME}:${BUILD_NUMBER}"

        // Ansible management server hostname or IP
        ANSIBLE_SERVER = 'ansible-server-ip-or-hostname'

        // SSH user on the Ansible server
        ANSIBLE_SSH_USER = 'ansadmin'

        // Absolute path to the playbook on the Ansible server
        PLAYBOOK_PATH = '/opt/docker/kube_deploy.yml'

        // Maven build output WAR location (relative to workspace)
        WAR_FILE = 'webapp/target/webapp.war'
    }

    // ── Build triggers ───────────────────────────────────────────────────────
    triggers {
        // Poll GitHub every 5 minutes for new commits
        pollSCM('H/5 * * * *')
    }

    // ── Pipeline options ─────────────────────────────────────────────────────
    options {
        // Keep last 10 builds (logs + artifacts)
        buildDiscarder(logRotator(numToKeepStr: '10'))

        // Abort the build if it runs longer than 30 minutes
        timeout(time: 30, unit: 'MINUTES')

        // Add timestamps to every console log line
        timestamps()

        // Do not allow concurrent builds of this pipeline
        disableConcurrentBuilds()
    }

    // =========================================================================
    // STAGES
    // =========================================================================
    stages {

        // ── STAGE 1: Checkout ─────────────────────────────────────────────
        stage('Checkout') {
            steps {
                echo '====== STAGE 1: Checking out source code ======'
                // Checks out the branch that triggered this build.
                // If using a Multibranch Pipeline the branch is auto-detected.
                checkout scm

                // Print the commit SHA for traceability
                sh 'git log --oneline -3'
            }
        }

        // ── STAGE 2: Build ────────────────────────────────────────────────
        stage('Build') {
            steps {
                echo '====== STAGE 2: Maven clean install (skip tests here) ======'
                // -DskipTests skips unit tests during the BUILD stage;
                // tests are run separately in the next stage for cleaner reporting.
                sh 'mvn clean install -DskipTests'
            }
        }

        // ── STAGE 3: Test ─────────────────────────────────────────────────
        stage('Test') {
            steps {
                echo '====== STAGE 3: Running unit tests ======'
                // Run only the test lifecycle; the previously compiled
                // classes are reused so this is fast.
                sh 'mvn test'
            }
            post {
                always {
                    // Publish JUnit XML reports to Jenkins test trend graphs.
                    // Requires: JUnit plugin
                    junit allowEmptyResults: true,
                          testResults: '**/target/surefire-reports/*.xml'

                    // Archive test result HTML report (optional)
                    publishHTML(target: [
                        reportDir  : 'target/site/surefire-report',
                        reportFiles: 'index.html',
                        reportName : 'Unit Test Report',
                        keepAll    : true,
                        allowMissing: true,
                        alwaysLinkToLastBuild: true
                    ])
                }
            }
        }

        // ── STAGE 4: Docker Build ─────────────────────────────────────────
        stage('Docker Build') {
            steps {
                echo "====== STAGE 4: Building Docker image: ${IMAGE_TAG} ======"
                // Copy the WAR into the Docker build context (project root)
                sh "cp ${WAR_FILE} webapp.war"

                // Build the Docker image using the project Dockerfile.
                // Tag: <dockerhub-user>/<image-name>:<jenkins-build-number>
                sh "docker build -t ${IMAGE_TAG} ."

                // Also tag as 'latest' for convenience
                sh "docker tag ${IMAGE_TAG} ${DOCKER_HUB_USER}/${IMAGE_NAME}:latest"

                echo "Image built successfully: ${IMAGE_TAG}"
            }
        }

        // ── STAGE 5: Docker Push ──────────────────────────────────────────
        stage('Docker Push') {
            steps {
                echo "====== STAGE 5: Pushing Docker image to Docker Hub ======"
                // withCredentials injects DOCKER_HUB_PASS as a masked variable.
                // Credential ID "dockerhub-credentials" must exist in Jenkins.
                withCredentials([usernamePassword(
                        credentialsId : 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS')]) {

                    // Login to Docker Hub (password piped via stdin for security)
                    sh 'echo $DOCKER_PASS | docker login -u $DOCKER_USER --password-stdin'

                    // Push versioned tag
                    sh "docker push ${IMAGE_TAG}"

                    // Push latest tag
                    sh "docker push ${DOCKER_HUB_USER}/${IMAGE_NAME}:latest"

                    // Logout immediately after push
                    sh 'docker logout'
                }
                echo "Image pushed: ${IMAGE_TAG}"
            }
        }

        // ── STAGE 6: Ansible Deploy ───────────────────────────────────────
        stage('Ansible Deploy') {
            steps {
                echo "====== STAGE 6: Triggering Ansible deployment via SSH ======"
                // sshagent loads the private key so we can SSH without a password.
                // Credential ID "ansible-ssh-key" must exist in Jenkins.
                sshagent(['ansible-ssh-key']) {
                    // SSH into Ansible server and run the Kubernetes deploy playbook.
                    // -o StrictHostKeyChecking=no  — avoids interactive prompt on first connect
                    // The IMAGE_TAG is passed as an extra variable so the playbook
                    // uses the exact build-number-tagged image.
                    sh """
                        ssh -o StrictHostKeyChecking=no \
                            ${ANSIBLE_SSH_USER}@${ANSIBLE_SERVER} \
                            "ansible-playbook ${PLAYBOOK_PATH} \
                             --extra-vars 'image_tag=${IMAGE_TAG}'"
                    """
                }
                echo 'Ansible playbook executed successfully.'
            }
        }

    } // end stages

    // =========================================================================
    // POST — Notification & Cleanup
    // =========================================================================
    post {

        success {
            echo '====== PIPELINE SUCCEEDED ======'
            // ── Email notification (requires Email Extension plugin) ──────
            emailext(
                to      : 'devops-team@example.com',
                subject : "✅ BUILD SUCCESS — ${JOB_NAME} #${BUILD_NUMBER}",
                body    : """
                    <p>Build <b>#${BUILD_NUMBER}</b> of <b>${JOB_NAME}</b> 
                    completed successfully.</p>
                    <p>Docker image pushed: <code>${IMAGE_TAG}</code></p>
                    <p><a href="${BUILD_URL}">View build details</a></p>
                """,
                mimeType: 'text/html'
            )
        }

        failure {
            echo '====== PIPELINE FAILED ======'
            emailext(
                to      : 'devops-team@example.com',
                subject : "❌ BUILD FAILED — ${JOB_NAME} #${BUILD_NUMBER}",
                body    : """
                    <p>Build <b>#${BUILD_NUMBER}</b> of <b>${JOB_NAME}</b> 
                    has FAILED.</p>
                    <p><a href="${BUILD_URL}console">View console output</a></p>
                """,
                mimeType: 'text/html'
            )
        }

        always {
            echo '====== Cleaning up local Docker images ======'
            // Remove locally built images to free disk space on the Jenkins agent
            sh """
                docker rmi ${IMAGE_TAG} || true
                docker rmi ${DOCKER_HUB_USER}/${IMAGE_NAME}:latest || true
            """

            // Clean the Jenkins workspace
            cleanWs()
        }

    } // end post

} // end pipeline

// =============================================================================
// VERIFICATION COMMANDS (run after the pipeline executes):
//
//   # Confirm image exists on Docker Hub
//   docker pull your-dockerhub-username/regapp:<BUILD_NUMBER>
//
//   # Check pods deployed on Kubernetes
//   kubectl get pods -n default
//
//   # Check Jenkins build status
//   # → Open: http://<jenkins-url>/job/<job-name>/<build-number>/
// =============================================================================
