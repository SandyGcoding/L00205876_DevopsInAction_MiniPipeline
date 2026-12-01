# L00205876_DevopsInAction_MiniPipeline
Demo Pipeline for Task3

Project Overview

Butters Veg is a Python application using Flask to allow users to buy and sell vegetables through a web browser.

This project demonstrates the eight stages of the DevOps lifecycle: Plan, Code, Build, Test, Release, Deploy, Operate and Monitor.

The completed CI/CD pipeline integrates GitHub, Jenkins, Pytest, SonarQube, pip-audit, Docker, Trivy, Docker Hub, Kubernetes, Minikube, Terraform, HCP Terraform, Prometheus and Grafana.

The following documentation records the development of my pipeline, including the challenges encountered, corrective measures and continuous improvements.

This repo will be used to demonstrate a small DevOps Pipeline.

I have written a Python Script which reads and Excel File.
The Excel File lists vegetables and their quanties.

The python file lists the items and their quantities.
It asks users if they would like to buy or sell veg.
When a user buys a vegetable, the quantity is depleted and the excel workbook is updated.

When a user sells a vegetable, they can add a vegetable not listed.
A default value of 0 is created and the excel workbook is updated with the new item and 0.
When the user enters a quantity, the workbook is updated.
If a user chooses to sell an item already listed, the workbook is updated.

I have manually tested the contingencies.

## Initial Approach – Superseded Implementation
I now need to create a java app which I have not done before, before I can run the build in Maven.

My overall goal is to deploy the code to website where users can buy and sell vegetables based on the quantity in stock.
Prior to this I would have manually created everything in AWS, hoped it worked.

Code - Build - Test - Release > Python, Java - Maven - JUnit, JaCoCo, SonarCube, Docker, AWS ECR
Having worked through the individual steps I realised I could not deploy my original python script and excel to an ec2 instance with the Java application so I needed to go back and change my Java app.
This was after I allowed my workflows to access the ECR using using AWS IAM and OIDC authentication.
As I has missed my assignment deadline, I took a less panicked approach to testing and got JaCoCo and SonarCube working - although security and code coverage could be improved. I did demonstrate some small improvements in coverage

The beauty of the pipeline is that it is easy to work back. I checked my docker file and double checked my AWS stacks did not reference the old java app.
I could have not re-named the app but I think re-naming it was a good way showing dependencies.
I also added a git ignore as I had not realised that every time I ran a Maven build locally, it updated the files in the target folder which are not needed for future builds.

This experience demonstrated that successful individual pipeline stages do not necessarily guarantee that the overall application is ready for deployment. It also highlighted the value of version control, automated testing and repeatable builds when changes are required.

I sucessfully deployed a Cloudformations stack using Infrasture as code and I demonstrated the instance stopped after 23:59.
Unfortunately the Java is not displaying what I want,
Then, possibly because it is late, my VS Code glitched and I messed up my branch commits with an onerous git ignore.
I use my Google Drive for my college work and laptop is old but a Google tip suggested I pause syncing when using GitHub. I suspect there may be a clash between GitHub changes and Google Drive searcging for changes even when it is not syncing.

I was unable to automate Deploymnent to EC2 using this pipeline structure. I have decided to restart with my original python code and look at more suitable tools. Trying to convert it to Java just to use Maven was not a good idea.


## Revised Approach – Python and Jenkins
I created a new Pipeline in Jenkins and configured this repository. I added a test script to see if Jenkins could read the JenkinsFile.

BUILD:
I installed Flask for Python on my local machine.
This will enable to users to ineract with the Butters Veg application through a web browser.
I added a requirements file which shows application Python dependencies. This will suppor consistent, reproducible builds across environments.


CODE:
After installing Flask, I modified my original code to allow user interaction on the web page.
I used PyTest to test bugs and coverage and I saved the results in the evidence folder. I also recorded an MP4 of the website working as expected on my local browser.
    1. A user can buy a vegetable listed and select a quantity
        A user cannot order more than the maximum quatity listed
        Zero quantity items show in stock but are not available to the user in the dropdown
        If a user orders more than 30units a prompt appears for the action to be confirmed or they can go back
    2. A user can sell a vegetable listed and add a quantity
        A user can add quantity they choose but they will be asked to confirm quantity if they add over 30units
    3. A user can sell an item not listed by selecting "Item not listed - Add new"
         Current Stock list will update with the new vegetable and quantity
         If a user adds an existing vegetable, the quantity in stock will increase but the Vegetable will not duplicate
         If a user tries to add symbols or numbers to the vegetable name they will be unable to add a quantity and complete their entry.
         If a user adds a decimal value to quantity they will be prompted to add a value greater than or equal to 1
            Letters are not permitted in this field.

BUILD:
I added the tests from PyTest to requirements and updated my JenkinsFile.
When I ran the build in Jenkins the Debugging test ran as per VSCode  the was 100%. As I had added Flash to the Python file for the HTML integration the test coverage had depleted as expected.
    
Tests:
In VSCode I added additional tests to the file test_Code_ButtersVegApp.py and ran the PyTests again. Coverage increased to 95%.

Security:
Static Code Analysis with SonarQube
I want to use SonarQube to identify code quality issues and potential security vulnerabilities.
    In SonarQube I created a local project called ButtersVeg and generated a project-specific analysis token
    In Jenkins I installed the SonarQube plugin to integrate the two tools
    I stored the SonarQube token as a secret text in Jenkins Credentials - no exposure in GitHub or Google Drive
    In Jenkins I configured http://localhost:9000 for the SonarQube Server connection and the automatic installation of the SonarQube Scanner latest version 8.5.0.16571

Security and Automated Pipeline Integration

SonarQube was successfully integrated into the Jenkins pipeline following the automated build and testing stages.
A `sonar-project.properties` configuration file was created to define the application source code, test directory, coverage report location and Quality Gate requirements.
Jenkins automatically executes the SonarQube Scanner, uploads the analysis results to the SonarQube server and waits for the Quality Gate result before allowing the pipeline to progress.

    Initial Static Analysis Results
    | Metric | Result |
    |---|---|
    | Jenkins execution | SUCCESS |
    | Quality Gate | PASSED |
    | Code coverage | 98.8% |
    | Code duplication | 0.0% |
    | Reliability | A |
    | Maintainability | A |
    | Security | D |
    | Security issues | 1 – High severity |
    | Security hotspots | 0 |

Security Issue Identified
 - SonarQube identified a high-severity security issue relating to Cross-Site Request Forgery (CSRF) protection within the Flask application.
 - This demonstrates the value of incorporating automated static analysis into the CI/CD pipeline, as the application passed all 30 automated tests but still contained a      potential security weakness.
 - The Quality Gate passed despite the identified security issue. This highlights the importance of reviewing Quality Gate conditions rather than relying solely on a         successful pipeline execution.

Analysis Warning
 - SonarQube issued a warning relating to Python version compatibility. The default analysis covers Python versions 3.10 to 3.14, whereas the current Jenkins build            environment uses Python 3.15.2.
 - The warning did not prevent successful analysis. Explicit Python version configuration will be considered once scanner compatibility has been confirmed.

Further Security Improvements
- Implement CSRF protection.
- Update automated integration tests to accommodate CSRF protection.
- Review and strengthen Quality Gate conditions.
- Introduce dependency vulnerability scanning.
- Demonstrate that security failures prevent further pipeline progression.

Screenshots of the successful Jenkins execution, SonarQube analysis results and identified security issue are retained in the Evidence directory.

Security Remediation – CSRF Protection

The initial SonarQube analysis identified a high-severity security issue relating to Cross-Site Request Forgery (CSRF), resulting in a security rating of D.
The following corrective measures were implemented:
- I integrated Flask-WTF to enable CSRF protection.
- Then added a CSRF token to the website transaction form.
- I generated a secure secret key and stored it within Jenkins Credentials rather than hardcoding it in the application or committing it to GitHub.
- I Restricted access to the secret key to the automated testing stage, following the principle of least privilege.
- I Updated the existing integration tests to accommodate CSRF protection.
- Then added three automated security tests to verify that missing and invalid tokens are rejected without modifying stock and that valid transactions are accepted.

Results – 27 November 2026
| Metric | Result |
|---|---|
| Automated tests | 33/33 passed |
| Test execution time | 3.57 seconds |
| Pytest statement coverage | 99% |
| SonarQube overall coverage | 98.9% |
| New code coverage | 100% |
| Security rating | Improved from D to A |
| Reliability rating | A |
| Maintainability rating | A |
| Open issues | 0 |
| Code duplication | 0.0% |
| Security hotspots | 0 |

The subsequent SonarQube analysis confirmed that the identified security issue had been resolved. All existing functional tests and the additional security tests passed, demonstrating successful remediation without introducing functional regressions.

Further demonstrates the importance of integrating static analysis, security remediation and automated regression testing into the CI/CD pipeline.

Invetsigate dependency vulnerability with Python Version and third party software - DONE

I installed Python 3.13 on my local machine to ensure I was within the recommended Python Version range recommended by SonarQube.
I modified my JenkinsFile to specify Python 3.13 both in the build and testing.
I specified Python 3.13 in sonar-project.properties.
There have been no changes made to the source code files.

I added vulneralability scanning using pip audit (version2.10.1) to the JenkinsFile while which will look at dependencies with  Flask and Flask-WTF, Openpyxl and other runtime dependencies.
This is now integrated into the Jenkins pipeline to automatically can installed Python dependencies for known security vulnerabilities.
The pipeline is configured to fail if vulnerabilities are detected, preventing affected builds from progressing to the Release phase.
The initial automated scan completed successfully, with no known vulnerabilities identified at the time of scanning. This complements SonarQube's static code analysis by extending security checks to third-party dependencies.


Release – Docker

I installed Docker Desktop on my local machine and created a Release branch and directory.
I created a separate requirements file for the application runtime dependencies so that testing tools are not included in the Docker image.
I created a DockerFile using a multi-stage build, a minimal Python 3.13 base image and a non-root user. I also added a .dockerignore file to exclude unnecessary files.
I successfully built the Docker image and ran the container locally. I was able to access my Butters Veg website through my browser.
Evidence of the successful Docker build and website running in the container is saved in the Evidence folder.

The next step is to automate the Docker build, container testing, vulnerability scanning and release to Docker Hub through Jenkins.

There were several build failures as I tried to improve security after Trivy identified over 54 High and Critical vulnerabilities.
I changed the Docker base image to Alpine Linux, which significantly reduced the number of vulnerabilities. However, while the container passed the smoke test, Trivy continued to identify a vulnerability relating to an older version of setuptools referenced in pip's bundled SBOM.
I modified my DockerFile to uninstall pip and setuptools from the runtime image. Build #32 was successful without relaxing the security requirements.

During the Docker build, pip generates a warning regarding execution as the root user. I reviewed this warning and confirmed that it relates to the image construction process rather than the running application. I configured my DockerFile to run the application as a non-root user (appuser) and removed pip and setuptools from the final runtime image to reduce the attack surface.

Deploy – Kubernetes and Minikube

Minikube was used to create a local Kubernetes environment for deploying the Butters Veg application.
The initial deployment was performed manually to verify that Kubernetes could retrieve the approved Docker image from Docker Hub and successfully run the application.
The deployment was then enhanced to include persistent storage, ensuring that changes to stock quantities were retained independently of the application container.
The following tests were successfully completed:
- Purchasing vegetables and confirming the updated stock quantity.
- Deliberately deleting the application pod.
- Verifying that Kubernetes automatically created a replacement pod.
- Confirming that the updated stock quantities were retained.

Following successful manual testing, the JenkinsFile was extended to automate the Kubernetes deployment. Jenkins now deploys the specific Docker image that has successfully passed the testing and security scanning stages.
Kubernetes Secrets are used to provide the application's secret key without storing sensitive information in GitHub.
The automated deployment was successful, and subsequent testing confirmed that business data was retained.
This demonstrates automated deployment, application recovery and data persistence. The underlying Minikube cluster and Kubernetes Secret were provisioned manually.

Monitoring – Prometheus and Grafana

I initially configured Prometheus and Grafana manually to gain a better understanding of both tools. I created four dashboard panels to monitor application availability, HTTP requests, response times and server errors. I also configured and successfully tested an alert for application unavailability.

When I restarted my environment the following morning, I discovered that my Grafana dashboard and login settings had been lost. I therefore added persistent storage for both Grafana and Prometheus and automated the provisioning of the dashboard and data source.

I tested the persistent storage by restarting both deployments and confirmed that historical metrics were retained.

Finally, I updated my JenkinsFile to automate the deployment of the monitoring infrastructure and verify that both tools were functioning correctly. The pipeline completed successfully.

Following the integration of all feature branches into main, I successfully executed the complete end-to-end Jenkins pipeline and saved the build results in my Evidence folder.

Added Trigger to Jenkins File before pushing README to test a Build will be triggered. Jenkins is set to check GitHub for changes every two minutes.
NOTE: After the Terraform trigger I increased the trigger time to 9mins as new builds take over 7mins.

Build #41 was triggered by the updated README after Build #40. The build was successful. I documented this with screen shots and I have now added the complete console output from Jenkins

I enabled branch protection on main to prevent direct changes and enforce the use of pull requests, including changes made by the repository administrator.

**Deployment Improvement – Terraform**

**Objective**
Improve the existing functioning CI/CD pipeline by introducing Terraform for automated infrastructure management.

**Rationale**
I prioritised completing a functioning pipeline before introducing additional infrastructure automation. Following the successful release of v1.0.0, I identified deployment as an opportunity for continuous improvement.

**Scope**
- Introduce Terraform to manage the application deployment, service and persistent volume claim.
- Integrate Terraform into the existing Jenkins pipeline.
- Retain the existing security controls and monitoring infrastructure.
- Protect existing stock data and securely manage Terraform state.

**Acceptance Criteria**
- Successful Terraform validation, planning and application.
- Successful automated deployment through Jenkins.
- Existing stock data retained.
- Application and monitoring functionality maintained.
- Successful end-to-end pipeline execution before merging into main.

**Risk Management**
Retain v1.0.0 as the stable baseline. Do not merge unsuccessful experimental changes into main.

### Deploy – Terraform

Having successfully implemented automated deployment using Kubernetes manifests, I decided to further improve my pipeline by introducing Terraform.
As a precaution, I removed Poll SCM Triggers from Jenkins to stop New Builds while I was making changes.

I configured HCP Terraform to manage the infrastructure state remotely, using local execution to communicate with my Minikube cluster. I imported my existing Deployment, Service and Persistent Volume Claim rather than recreating the infrastructure.

The initial Terraform plan identified three unintended security configuration changes. I amended Main.tf to retain the existing security settings before proceeding.

Although the Terraform configuration passed validation, the initial deployment failed due to Windows line endings in the shell commands. I investigated the error, converted Main.tf to Unix (LF) format and added a .gitattributes file to prevent recurrence.

The subsequent deployment was successful, and a further Terraform plan confirmed that no additional infrastructure changes were required. I also verified application functionality and the integrity of the existing stock data.

The next step is to integrate Terraform into Jenkins, replacing the existing application deployment commands while retaining the automated monitoring deployment.

#### Terraform Integration with Jenkins ####

Following successful local testing, I updated my JenkinsFile to incorporate Terraform into the Deploy stage of my pipeline.
Jenkins dynamically passes the approved Docker image reference to Terraform, eliminating the need for manual input. Authentication with HCP Terraform is managed securely through Jenkins credentials.

I also introduced an automated safety check to prevent Terraform from applying plans that would delete or replace existing infrastructure.
Terraform now manages the application Deployment, Service and Persistent Volume Claim, while kubectl continues to perform operational verification and manage the monitoring infrastructure.

The complete pipeline was successfully tested on the Terraform branch before merging into main.

After the Terraform Branch was merged with main and the Poll SCM Trigger was added back to Jenkins, and Build 48 was Triggered. The Build ran successfully with Terraform and the console output has been saved in Evidence.

****Environment and Prerequisites***
The pipeline operates within a local Windows environment and requires:
Git and GitHub
Python 3.13
Java JDK 25
Jenkins controller and connected agent
SonarQube
Docker Desktop and Docker Hub
Minikube and kubectl
Terraform and HCP Terraform
Configured Jenkins credentials and Kubernetes Secret
Jenkins automates the build, testing, security scanning, release, application deployment and monitoring deployment. The underlying local environment must be running before the pipeline is executed.

Accessing the Application and Monitoring Tools
The following commands are used in separate terminals to access the deployed services:
Butters Veg – localhost:8081
kubectl --context minikube port-forward service/butters-veg-service 8081:80
Prometheus – localhost:9090
kubectl --context minikube port-forward service/prometheus-service 9090:9090
Grafana – localhost:3000
kubectl --context minikube port-forward service/grafana-service 3000:3000

Documentation Branch was created for final README and evidence as branch security prevents commits to the main.
