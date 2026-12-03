pipeline {
    agent any

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
    }

    triggers {
        // Equivalent trigger to GitHub webhook when Jenkins runs on a local workstation
        pollSCM('H/5 * * * *')
    }

    parameters {
        string(
            name: 'IMAGE_TAG',
            defaultValue: '',
            description: 'Optional release tag override (defaults to v1.0.<BUILD_NUMBER>-<GIT_SHORT_SHA>)'
        )
        choice(
            name: 'DEPLOY_TARGET',
            choices: ['local', 'aws-ec2'],
            description: 'Deployment target environment'
        )
        booleanParam(
            name: 'PUSH_TO_ECR',
            defaultValue: false,
            description: 'Push versioned images to Amazon ECR (requires aws-region and ecr-registry credentials)'
        )
        booleanParam(
            name: 'ROLLBACK_ON_FAILURE',
            defaultValue: true,
            description: 'Roll back to previous release tag if Verify fails'
        )
        string(
            name: 'LOCAL_NGINX_PORT',
            defaultValue: '8088',
            description: 'Host port mapped to Nginx gateway during local Jenkins builds'
        )
    }

    environment {
        PROJECT_NAME         = 'microservices-devops'
        COMPOSE_PROJECT_NAME = 'microservices-devops'
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    checkout scm
                    env.GIT_SHORT_SHA    = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.RELEASE_TAG      = params.IMAGE_TAG?.trim() ? params.IMAGE_TAG.trim() : "v1.0.${env.BUILD_NUMBER}-${env.GIT_SHORT_SHA}"
                    env.LOCAL_NGINX_PORT = params.LOCAL_NGINX_PORT?.trim() ?: '8088'
                    echo "Checked out commit ${env.GIT_SHORT_SHA}; release tag = ${env.RELEASE_TAG}; local nginx port = ${env.LOCAL_NGINX_PORT}"
                }
            }
        }

        stage('Validate') {
            steps {
                sh '''
                    set -euo pipefail
                    if [ ! -f .env ]; then
                        if [ -f /workspace/microservices-devops/.env ]; then
                            cp /workspace/microservices-devops/.env .env
                        else
                            cp .env.example .env
                        fi
                    fi
                    NGINX_PORT=${LOCAL_NGINX_PORT} IMAGE_TAG=${RELEASE_TAG} docker compose -f docker-compose.yml config --quiet
                    docker build -f nginx/Dockerfile -t microservices/nginx-validate:${RELEASE_TAG} nginx
                    if command -v terraform >/dev/null 2>&1; then
                        terraform -chdir=terraform fmt -check -recursive
                        terraform -chdir=terraform init -backend=false -input=false >/dev/null
                        terraform -chdir=terraform validate
                    fi
                '''
            }
        }

        stage('Build') {
            steps {
                sh '''
                    set -euo pipefail
                    NGINX_PORT=${LOCAL_NGINX_PORT} IMAGE_TAG=${RELEASE_TAG} docker compose -f docker-compose.yml build
                '''
            }
        }

        stage('Tag') {
            steps {
                sh '''
                    set -euo pipefail
                    for svc in user-service product-service order-service nginx-gateway; do
                        docker tag microservices/${svc}:${RELEASE_TAG} microservices/${svc}:latest
                    done
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    set -euo pipefail
                    NGINX_PORT=${LOCAL_NGINX_PORT} IMAGE_TAG=${RELEASE_TAG} docker compose -f docker-compose.yml up -d
                    echo "Waiting for Nginx gateway health on micro_network..."
                    docker run --rm --network micro_network curlimages/curl:8.10.1 \
                        sh -c 'for i in $(seq 1 30); do curl -fsS http://nginx/health && exit 0; sleep 2; done; exit 1'
                    docker run --rm --network micro_network -i -e BASE_URL=http://nginx python:3.7-slim python - < tests/test_smoke.py
                '''
            }
        }

        stage('Push to ECR') {
            when {
                expression { return params.PUSH_TO_ECR || params.DEPLOY_TARGET == 'aws-ec2' }
            }
            steps {
                withCredentials([
                    string(credentialsId: 'aws-region-id', variable: 'AWS_REGION'),
                    string(credentialsId: 'aws-ecr-registry', variable: 'ECR_REGISTRY')
                ]) {
                    withAWS(credentials: 'aws-ecr-push-creds', region: "${AWS_REGION}") {
                        sh '''
                            set -euo pipefail
                            aws ecr get-login-password --region "${AWS_REGION}" | docker login --username AWS --password-stdin "${ECR_REGISTRY}"
                            for svc in user-service product-service order-service; do
                                docker tag microservices/${svc}:${RELEASE_TAG} ${ECR_REGISTRY}/${PROJECT_NAME}-${svc}:${RELEASE_TAG}
                                docker tag microservices/${svc}:${RELEASE_TAG} ${ECR_REGISTRY}/${PROJECT_NAME}-${svc}:latest
                                docker push "${ECR_REGISTRY}/${PROJECT_NAME}-${svc}:${RELEASE_TAG}"
                                docker push "${ECR_REGISTRY}/${PROJECT_NAME}-${svc}:latest"
                            done
                        '''
                    }
                }
            }
        }

        stage('Deploy to EC2') {
            steps {
                script {
                    if (params.DEPLOY_TARGET == 'aws-ec2') {
                        withCredentials([
                            string(credentialsId: 'aws-region-id', variable: 'AWS_REGION'),
                            string(credentialsId: 'aws-ecr-registry', variable: 'ECR_REGISTRY'),
                            string(credentialsId: 'ec2-host-ip', variable: 'EC2_HOST'),
                            sshUserPrivateKey(credentialsId: 'ec2-ssh-key', keyFileVariable: 'SSH_KEY_FILE', usernameVariable: 'EC2_USER')
                        ]) {
                            sh '''
                                set -euo pipefail
                                SSH_OPTS="-i ${SSH_KEY_FILE} -o StrictHostKeyChecking=accept-new"

                                ssh ${SSH_OPTS} "${EC2_USER}@${EC2_HOST}" "if [ -f /opt/microservices/.current_tag ]; then cp /opt/microservices/.current_tag /opt/microservices/.previous_tag; fi"

                                scp ${SSH_OPTS} docker-compose.prod.yml "${EC2_USER}@${EC2_HOST}:/opt/microservices/docker-compose.prod.yml"
                                scp ${SSH_OPTS} -r nginx monitoring "${EC2_USER}@${EC2_HOST}:/opt/microservices/"

                                ssh ${SSH_OPTS} "${EC2_USER}@${EC2_HOST}" "
                                    set -euo pipefail
                                    cd /opt/microservices
                                    aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_REGISTRY}
                                    export ECR_REGISTRY=${ECR_REGISTRY}/${PROJECT_NAME}
                                    export IMAGE_TAG=${RELEASE_TAG}
                                    docker compose -f docker-compose.prod.yml pull
                                    docker compose -f docker-compose.prod.yml up -d --remove-orphans
                                    echo '${RELEASE_TAG}' > /opt/microservices/.current_tag
                                "
                            '''
                        }
                    } else {
                        sh '''
                            set -euo pipefail
                            echo "Local deployment active via docker-compose.yml (release ${RELEASE_TAG})"
                            docker compose -f docker-compose.yml ps
                        '''
                    }
                }
            }
        }

        stage('Verify') {
            steps {
                script {
                    if (params.DEPLOY_TARGET == 'aws-ec2') {
                        withCredentials([string(credentialsId: 'ec2-host-ip', variable: 'EC2_HOST')]) {
                            sh '''
                                set -euo pipefail
                                for endpoint in /health /api/users /api/products /api/orders; do
                                    echo "Verifying http://${EC2_HOST}${endpoint}"
                                    curl -fsS --retry 5 --retry-delay 3 "http://${EC2_HOST}${endpoint}" >/dev/null
                                done
                                echo "All EC2 microservice endpoints verified healthy for ${RELEASE_TAG}."
                            '''
                        }
                    } else {
                        sh '''
                            set -euo pipefail
                            docker run --rm --network micro_network curlimages/curl:8.10.1 \
                                sh -c 'for ep in /health /api/users /api/products /api/orders; do echo "Verifying http://nginx${ep}"; curl -fsS "http://nginx${ep}" >/dev/null; done'
                            echo "All local microservice endpoints verified healthy for ${RELEASE_TAG}."
                        '''
                    }
                }
            }
        }
    }

    post {
        failure {
            echo "Pipeline failed at release ${env.RELEASE_TAG}. Collecting container logs..."
            sh '''
                docker compose -f docker-compose.yml logs --tail=50 || true
            '''
            script {
                if (params.DEPLOY_TARGET == 'aws-ec2' && params.ROLLBACK_ON_FAILURE) {
                    echo "Triggering automated rollback on EC2 to previous tag if present..."
                    withCredentials([
                        string(credentialsId: 'ec2-host-ip', variable: 'EC2_HOST'),
                        sshUserPrivateKey(credentialsId: 'ec2-ssh-key', keyFileVariable: 'SSH_KEY_FILE', usernameVariable: 'EC2_USER')
                    ]) {
                        sh '''
                            SSH_OPTS="-i ${SSH_KEY_FILE} -o StrictHostKeyChecking=accept-new"
                            ssh ${SSH_OPTS} "${EC2_USER}@${EC2_HOST}" '
                                if [ -f /opt/microservices/.previous_tag ]; then
                                    PREV_TAG=$(cat /opt/microservices/.previous_tag)
                                    cd /opt/microservices
                                    IMAGE_TAG="$PREV_TAG" docker compose -f docker-compose.prod.yml up -d
                                    echo "Rolled back to $PREV_TAG"
                                fi
                            ' || true
                        '''
                    }
                }
            }
        }
        success {
            echo "Deployment succeeded for release ${env.RELEASE_TAG}."
        }
    }
}
