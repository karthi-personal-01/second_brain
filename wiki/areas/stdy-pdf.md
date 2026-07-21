---
id: f7d7ea87-d4f2-49c4-8853-ace10f0917cc
title: stdy.pdf
category: areas
tags:
- docker
- data
- container
- class
- numbers
summary: "stdy.pdf -                      Study Notes Compilation\nMachine Learning\
  \ \x7F Math Reference \x7F"
captured_at: '2026-07-21T16:15:45.681795Z'
---

# stdy.pdf

## Overview

                     Study Notes Compilation
Machine Learning  Math Reference  Git & GitHub  Docker  OOP  AWS




Compiled reference notes covering core CS/DevOps fundamentals, interview prep tables, and quick-reference
cheat sheets.
   Section 1: Introduction to Machine Learning

  1. What is Artificial Intelligence?

  AI is the ability of machines to think, learn, and make decisions like humans.
        Siri (voice assistant)
        Google Maps (smart navigation)
        Self-driving cars

  2. What is Machine Learning?

  ML is a part of AI where machines learn from data without being explicitly programmed.
        Netflix recommendations (suggests movies you like)
        Spam email filtering (identifies spam emails)

  3. Difference Between AI, ML & Data Science

   Concept                            Description

   Artificial Intelligence (AI)       The broader concept. Includes any technique that enables machines to mimic human intelligence.

   Machine Learning (ML)              A subset of AI. Allows machines to learn from data and improve over time.

   Data Science (DS)                  Uses ML along with statistics, data analysis, and visualization to extract useful insights.


  4. Types of Machine Learning

   Type                             Description                                                    Example

   Supervised Learning              Trained on labeled data; learns relationship between input and output; makes predictions.House price prediction

   Unsupervised Learning            Trained on unlabeled data; finds patterns/groups on its own.Customer segmentation

   Reinforcement Learning           Learns by trying actions in an environment; gets rewards and learns best strategy.Game-playing AI


  Key Takeaway: AI is the big picture. ML is how machines learn from data. Data Science applies ML + analysis to
  solve real-world problems.
   Section 2: Math Reference Notes

  Important Numbers
       Natural numbers → 1, 2, 3, 4, 5, 6, ...
       Even numbers → 2, 4, 6, 8, 10, 12, ...
       Odd numbers → 1, 3, 5, 7, 9, 11, ...
       Whole numbers → 0, 1, 2, 3, 4, 5, ...
       Integer numbers → ..., -3, -2, -1, 0, 1, 2, 3, ...
       Prime numbers → 2, 3, 5, 7, 11, ...
       Composite numbers → 4, 6, 8, 9, 10, 12, ...
       Co-prime numbers → (5,7), (2,3), (8,15)
       Rational numbers → 0, 1/2, -3/1, 5, -1, √4
       Irrational numbers → π, √2, √3, √5, √7
       Real numbers = Rational + Irrational (Examples: 2, -5, 0, 1/2, √2, π)
       Imaginary numbers → √-1, √-4, √-9 (these are not real numbers)
       Smallest prime number = 2    Smallest even prime = 2
       Smallest composite number = 4    Smallest whole number = 0    Smallest natural number = 1
       π (Pi) ≈ 22/7 or 3.14159

  Note: √4 is rational because √4 = 2, but √2 and √3 are irrational.

  Square Numbers [1 to 100] — Sample

   n                   n²

   1                   1

   5                   25

   10                  100

   25                  625

   50                  2500

   75                  5625

   100                 10000

  Full table (1² through 100²) is available in the original source notes.

  Cube Numbers [1 to 100] — Sample

   n                   n³

   1                   1

   5                   125

   10                  1000
 25                 15625

 50                 125000

 100                1000000


Roman Numerals [1 to 100] — Key Values

 Symbol             Value

 I                  1

 V                  5

 X                  10

 L                  50

 C                  100

 D                  500

 M                  1000

Full 1–100 listing follows standard combination rules (e.g., IV=4, IX=9, XL=40, XC=90).

Trigonometric Values Table [0° to 360°]

 Angle              sinθ                      cosθ                     tanθ

 0°                 0                         1                        0

 30°                1/2                       √3/2                     1/√3

 45°                1/√2                      1/√2                     1

 60°                √3/2                      1/2                      √3

 90°                1                         0                        undefined

 180°               0                         -1                       0

 270°               -1                        0                        undefined

 360°               0                         1                        0


Quick Remember: sin(360°-θ) = -sinθ  |  cos(360°-θ) = cosθ  |  tan(360°-θ) = -tanθ
Important: Use special angles 0°, 30°, 45°, 60°, 90° first, then apply signs in each quadrant.

Percentage / Fraction Conversion — Sample

 Fraction                 Percentage

 1/2                      50%

 1/3                      33.33%

 1/4                      25%
 2/3                      66.67%

 3/4                      75%

 1/8                      12.5%


Rule: Fraction × 100 = Percentage

Multiplication Tables [2 to 20] & Square Roots [1 to 100]

Full multiplication tables of 2 through 20, complete tables grid [1-50], and square roots √1=1 through
√10000=100 are included in the original source notes as reference sheets.
    Section 3: Git & GitHub Handbook

  1. Git & GitHub Fundamentals

  Git is a distributed version control system. It helps developers track changes in code, collaborate with others,
  and manage different versions of a project efficiently.

  GitHub is a cloud-based platform that hosts Git repositories, providing tools for collaboration, code review,
  issue tracking, and project management.

   Version Control (Git)                                          Source Control

   Tracks every change (history)                                  Only latest version is available

   Can revert to any previous version                             Cannot go back to previous versions

   Allows offline work                                            Requires constant connection

   Example: Git                                                   Example: CVS, Subversion


  2. How Git Works — Architecture

  Git has 4 main areas where code and changes move:
        Working Directory — local folder where files are created/edited/deleted
        Staging Area (Index) — temporary area for changes added via git add
        Local Repository — .git folder storing commits with unique hash IDs
        Remote Repository (GitHub) — hosted copy of the project

  Flow: Working Directory → (git add) → Staging Area → (git commit) → Local Repository → (git push) →
  Remote Repository. Use git pull to bring remote changes back to local.

  3. Essential Git Commands

   Command                                     Description

   git clone <url>                             Clones a remote repository into your local machine

   git init                                    Initializes a new Git repository

   git status                                  Shows status of working directory

   git add <file> / .                          Adds file(s) to the staging area

   git commit -m "msg"                         Commits the staged changes to local repository

   git push origin <branch>                    Pushes committed changes to remote repository

   git pull origin <branch>                    Fetches and merges changes from remote repository

   git fetch origin                            Fetches changes but doesn't merge

   git log                                     Shows commit history

   git diff / git diff --staged                Shows unstaged / staged changes

   git restore <file>                          Discards changes in working directory or unstages
   git rm <file>                             Removes file from working dir and staging area

   git mv old.txt new.txt                    Renames or moves a file

   git show <commit_id>                      Shows details of a commit


  4. Branching & Merging
       main/master — production-ready code
       feature/* — new features
       release/* — preparing for a release
       hotfix/* — urgent bug fixes in production
       develop — integration branch for features

  Commands: git branch, git branch <name>, git checkout <name>, git switch <name>, git branch -d <name>
  (delete), git checkout -b <name> (create + switch)

  5. Merge vs Rebase

   Aspect                    Merge                                         Rebase

   History                   Preserves history (with merge commit)         Creates linear history

   Commit IDs                No change in existing commits                 Changes commit IDs

   Safety                    Safe on shared branches                       Not safe on shared branches

   Command                   git merge                                     git rebase


  Golden Rule: Never rebase commits that have already been pushed and shared. Use MERGE when working on
  team/shared branches; use REBASE when working on your own feature branch before creating a Pull Request.

  6. GitHub Workflow & Collaboration

  Typical Workflow: Fork → Clone → Create Branch → Make Changes → Commit → Push → Pull Request →
  Code Review → Merge → Delete Branch
       Fork — create your own copy of the repository on GitHub
       Clone — clone the forked repository to your local machine
       Pull Request (PR) — request to merge changes into another branch
       Issue — used to track tasks, bugs, or feature requests

  7. Undo Operations & Best Practices

   Command                     Use                                                         Safe on Shared Repo?

   git reset                   Undo commits by moving HEAD                                 No (if used improperly)

   git revert                  Undo commits by creating a new commit                       Yes (Safe)

   git restore                 Undo changes in working directory or staging                Yes
   git stash                   Temporarily save changes without committing                Yes

       Commit frequently with meaningful messages
       Pull latest changes before starting work
       Keep branches small and focused
       Use feature branches for new work
       Never push directly to main
       Review code via Pull Requests
   Section 4: Docker Notes

  1. What is Docker?

  Docker is an open-source platform that helps build, ship, and run applications inside containers. It allows an
  application to run consistently on any environment.

  2. Why Docker was Created?
       “It works on my machine” problem
       Different environments across dev/staging/prod
       Heavy virtual machines
       Complex configuration
       Slow deployment

  3. Benefits of Docker
       Lightweight — containers are smaller and use fewer resources
       Portable — build once, run anywhere
       Consistent — same environment everywhere
       Fast Deployment — start containers in seconds
       Isolation — each container runs isolated from others
       Scalability — easy to scale applications

  4. Image vs Container vs Dockerfile

   Feature                 Image                                          Container

   Definition              Blueprint or template (read-only)              Running instance of image

   State                   Static                                         Dynamic

   Change                  Cannot be changed                              Can be changed

   Life                    Permanent until deleted                        Temporary, can be stopped/removed

   Size                    Larger                                         Smaller

   Examples                ubuntu:22.04, mysql:8, nginx:latest            Running nginx, mysql container

  Dockerfile is a text file with instructions to build a Docker image. Flow: Write Dockerfile → (docker build) →
  Image → (docker run) → Container → (docker stop) → Stopped Container → (docker rm) → Removed

  5. Sample Dockerfile

  FROM openjdk:17-jdk-slim # Base image
  WORKDIR /app # Set working directory
  COPY app.jar . # Copy file to container
  ENV APP_ENV=production # Set environment variable
EXPOSE 8080 # Expose port
CMD ["java", "-jar", "app.jar"] # Command to run app

6. CMD vs ENTRYPOINT

 CMD                                                         ENTRYPOINT

 Provides default command/arguments                          Configures container to run as executable

 Can be overridden when running container                    Cannot be overridden easily

 Only one CMD instruction is respected                       Only one ENTRYPOINT instruction is respected

 Used mostly for defining default behavior                   Used when container must always run a specific program


7. Docker Networking

 Network Type                Description

 Bridge (default)            Containers on the same bridge can communicate; can access outside network

 Host                        Container shares the host network. No isolation at network level

 None                        Container has no network access. Useful for complete isolation

 Overlay                     Connects containers across multiple Docker hosts (Swarm mode)


8. Storage in Docker

 Feature                     Volume                                        Bind Mount

 Managed by                  Docker                                        Host

 Location                    Inside Docker host                            Anywhere on host system

 Portability                 High                                          Lower (depends on host path)

 Backup                      Easy (docker volume backup)                   Manual

 Best for                    Production                                    Development


9. Docker Compose

Docker Compose is a tool for defining and running multi-container Docker applications. With a single YAML file,
you can configure all the services, networks, and volumes required for your app.

Key commands: docker compose up (build+start all services), docker compose up -d (detached mode), docker
compose down (stop and remove containers/networks), docker compose logs, docker compose ps, docker
compose build

10. Docker Container Lifecycle
  Created → (docker start) → Running → (docker pause/unpause) → Paused → (docker stop) → Stopped →
  (docker rm) → Removed
        Created — container is created but not started
        Running — container is up and running
        Paused — container is running but all processes are paused
        Stopped — container is stopped but still exists
        Removed — container is deleted and cannot be recovered

  11. Docker Commands Cheat Sheet

   Command                                           Description

   docker --version                                  Check Docker version

   docker info                                       Display system-wide information

   docker login / logout                             Login/logout to Docker registry

   docker search <image>                             Search image on Docker Hub

   docker pull <image>                               Download image from registry

   docker images                                     List all downloaded images

   docker rmi <image-id>                             Remove an image

   docker build -t <name> .                          Build image from Dockerfile

   docker run <image>                                Run a container

   docker run -d <image>                             Run container in detached mode

   docker ps / docker ps -a                          List running / all containers

   docker start/stop/restart <id>                    Start, stop, or restart a container

   docker rm / rm -f <id>                            Remove a stopped / force-remove running container

   docker logs <id>                                  View logs of a container

   docker exec -it <id> bash                         Access shell of running container

   docker inspect <id>                               Inspect container details

   docker cp <src> <id>:<dest>                       Copy files to/from container

   docker network ls / volume ls                     List all networks / volumes
   Section 5: OOP Concepts — Full Handbook

  What is OOPS?

  OOPS (Object-Oriented Programming System) is a programming paradigm based on the concept of “Objects,”
  which can contain data in the form of fields (attributes) and code in the form of procedures (methods).
       Makes programs easier to understand, maintain, and modify
       Provides data security by data hiding
       Supports reusability through inheritance
       Allows flexibility through polymorphism
       Helps in modeling real-world entities

  Main Concepts: Class, Object, Inheritance, Polymorphism, Abstraction, Encapsulation

  1. Class

  A class is a blueprint or template for creating objects. It defines a set of attributes (data) and methods
  (functions) that objects of the class will have. A class does not occupy memory — it's a user-defined data type.

  2. Object

  An object is a real-world entity which is an instance of a class. It has state (data) and behavior (methods). Each
  object occupies memory and has its own copy of data.

  3. Method

  A method is a block of code that performs a specific task, defined inside a class, used to define the behavior of
  objects. Methods can return a value or nothing (void).

  4. Constructor

  A constructor is a special method used to initialize objects. It is called automatically when an object is created.
       Constructor name is the same as class name
       It has no return type, not even void
       It is called automatically when object is created
       A class can have multiple constructors (constructor overloading)
       If no constructor is written, Java provides a default constructor

  5. Inheritance

  Inheritance is a mechanism where a new class (child/subclass) acquires the properties and behaviors (fields
  and methods) of an existing class (parent/superclass). It promotes code reusability and establishes an IS-A
  relationship.
       Types: Single, Multilevel, Hierarchical, Multiple, Hybrid
       Java does not support multiple inheritance with classes (but supports it using interfaces)
  6. Polymorphism

  Polymorphism means “many forms.” It allows one interface to be used for different types. Achieved via Method
  Overloading and Method Overriding.

   Feature                     Method Overloading                              Method Overriding

   Type                        Compile-time                                    Run-time

   Where                       Same class                                      Different class (Inheritance)

   Key Point                   Increases readability                           Achieves runtime polymorphism


  7. Abstraction

  Abstraction is the process of hiding implementation details and showing only the essential features or
  functionality to the user.

   Feature                     Abstract Class                                      Interface

   Methods                     Can have abstract &amp; non-abstract methodsOnly abstract methods (default)

   Variables                   Any type                                            Only public static final

   Inheritance                 Class can extend only one abstract class            Class can implement multiple interfaces

   Constructor                 Can have constructors                               Cannot have constructors


  8. Encapsulation

  Encapsulation is the mechanism of wrapping data (variables) and code (methods) together as a single unit and
  restricting direct access to some of the object's components. It helps in data hiding and protects data from
  unauthorized access.
        Class variables should be private
        Access to variables is provided through public getter and setter methods
        Protects data from being modified by accident
        Improves code maintainability and flexibility

  OOPS Concepts Summary

   Concept                     Real-world Example                                           Main Benefit

   Class                       Car Blueprint                                                Models entities, promotes organization

   Object                      Actual cars created from the class                           Represents real entities

   Inheritance                 Child inherits traits from parents                           Promotes reusability, IS-A relationship

   Polymorphism                One remote control operates TV/AC/Music                      Flexibility, extensible code

   Abstraction                 ATM machine (user sees only options)                         Reduces complexity

   Encapsulation               Bank account hides balance, allows access via methodsProtects data, improves security
   Section 6: AWS Notes

  What is AWS?

  AWS (Amazon Web Services) is a cloud computing platform provided by Amazon. It offers a wide range of
  services like compute, storage, database, networking, security, machine learning, analytics, etc. on demand
  over the internet.
       No upfront cost    Pay-as-you-go    Highly scalable
       High availability & reliability    Global infrastructure    Security and compliance

  AWS Global Infrastructure
       Region — physical location with multiple data centers (e.g., us-east-1)
       Availability Zone (AZ) — one or more discrete data centers with redundant power/networking
       Edge Location — sites used by CloudFront to cache content closer to users
       Local Zones — extensions of a Region closer to large population centers
       Wavelength Zones — infrastructure deployments closer to 5G mobile users

  Production Tip: Always design your applications to span multiple AZs in a Region to avoid a single point of failure.

  Core Compute Services

   Service                                 Use Case

   EC2                                     Virtual machines in the cloud

   Lambda                                  Run code without managing servers (serverless)

   ECS                                     Run and manage Docker containers

   EKS                                     Run Kubernetes clusters

   Elastic Beanstalk                       Easy deployment of applications

   Auto Scaling                            Automatically adjust capacity

   Elastic Load Balancer                   Distribute traffic across targets


  Storage Services

   Service                 Type                            Use Case

   S3                      Object                          Backups, media, data lake

   EBS                     Block                           Used by EC2 instances (OS, DB)

   EFS                     File                            Shared file system for multiple EC2s

   Glacier                 Object (Archive)                Long-term archival, retrieval mins-hours


  Database Services
   Service               Type                             Best For

   RDS                   Relational (SQL)                 Managed relational DBs — MySQL, PostgreSQL, Oracle, SQL Server

   Aurora                Relational (SQL)                 AWS-designed, MySQL/PostgreSQL compatible, high performance

   DynamoDB              NoSQL Key-Value                  Massive scalability, single-digit ms latency

   ElastiCache           Cache (Redis/Memcached)          In-memory caching to reduce DB load

   Redshift              Data Warehouse                   Analytics, business intelligence


  Networking in AWS
        VPC — logically isolated section of AWS cloud
        Subnets — public (route to internet) vs private (no direct internet access)
        Internet Gateway (IGW) — allows communication between VPC and the internet
        NAT Gateway — allows private subnet instances to access internet, blocks inbound
        Route Tables — contains rules that determine where network traffic is directed
        Security Groups — stateful firewall at instance level
        Network ACL (NACL) — stateless firewall at subnet level

  Security & IAM

  AWS uses a shared responsibility model: AWS secures the cloud (infrastructure), you secure what's in the
  cloud (data, IAM, OS configuration).
        IAM Users — represent people/apps with long-term access
        IAM Groups — collection of IAM users, permissions applied to groups
        IAM Roles — used by services/apps to access resources, no long-term credentials
        MFA — recommended for all root and IAM users
        Key services: KMS (encryption keys), Secrets Manager, Shield (DDoS), CloudTrail (audit), Inspector
         (vulnerabilities)

  Monitoring & DevOps

   Service                            Purpose

   CloudWatch                         Monitoring, metrics, logs, alarms, dashboards

   CloudTrail                         Audit log of API calls and user activity

   SNS                                Push notifications to users/systems

   SQS                                Message queue for decoupling services

   CodePipeline                       Automate build, test, deployment process

   CodeBuild                          Compiles source code and runs tests

   CodeDeploy                         Automates deployments to environments
  Architecture Patterns & Best Practices
       Three-Tier Architecture — Presentation, Application, Data layers
       Microservices — independent services deployed and scaled separately (ECS/EKS/Lambda)
       Serverless — build/run apps without managing servers (Lambda, API Gateway, DynamoDB)
       Event-Driven — components communicate via events (SNS, SQS, EventBridge)
       High Availability — deploy resources across multiple AZs
       Auto Scaling & Load Balancing — adjust capacity automatically, distribute traffic

  Well-Architected Framework Pillars: Security, Reliability, Performance Efficiency, Cost Optimization, Operational
  Excellence
