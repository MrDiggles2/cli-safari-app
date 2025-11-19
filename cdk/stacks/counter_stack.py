from aws_cdk import (
    Stack,
    Duration,
    aws_ec2 as ec2,
    aws_rds as rds,
    aws_ecs as ecs,
    aws_ecs_patterns as ecs_patterns,
    aws_secretsmanager as secretsmanager,
    RemovalPolicy,
)
from constructs import Construct
import json


class CounterStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Create VPC
        vpc = ec2.Vpc(self, "CounterVPC",
            max_azs=2,
            nat_gateways=1
        )

        # Create database credentials secret
        db_credentials = secretsmanager.Secret(self, "DBCredentials",
            generate_secret_string=secretsmanager.SecretStringGenerator(
                secret_string_template=json.dumps({"username": "postgres"}),
                generate_string_key="password",
                exclude_punctuation=True,
                include_space=False,
                password_length=16
            )
        )

        # Create RDS Postgres instance
        db_instance = rds.DatabaseInstance(self, "CounterDB",
            engine=rds.DatabaseInstanceEngine.postgres(
                version=rds.PostgresEngineVersion.VER_15_3
            ),
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.BURSTABLE3,
                ec2.InstanceSize.MICRO
            ),
            vpc=vpc,
            vpc_subnets=ec2.SubnetSelection(
                subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS
            ),
            credentials=rds.Credentials.from_secret(db_credentials),
            database_name="counter_db",
            allocated_storage=20,
            max_allocated_storage=100,
            multi_az=False,
            publicly_accessible=False,
            removal_policy=RemovalPolicy.DESTROY,  # For dev/test only
            deletion_protection=False  # For dev/test only
        )

        # Create ECS Cluster
        cluster = ecs.Cluster(self, "CounterCluster",
            vpc=vpc,
            container_insights=True
        )

        # Create Fargate Service with ALB
        fargate_service = ecs_patterns.ApplicationLoadBalancedFargateService(
            self, "CounterService",
            cluster=cluster,
            cpu=256,
            memory_limit_mib=512,
            desired_count=2,
            task_image_options=ecs_patterns.ApplicationLoadBalancedTaskImageOptions(
                image=ecs.ContainerImage.from_asset("../app"),
                container_port=5000,
                environment={
                    "DB_HOST": db_instance.db_instance_endpoint_address,
                    "DB_PORT": db_instance.db_instance_endpoint_port,
                    "DB_NAME": "counter_db",
                    "DB_USER": "postgres"
                },
                secrets={
                    "DB_PASSWORD": ecs.Secret.from_secrets_manager(
                        db_credentials,
                        field="password"
                    )
                }
            ),
            public_load_balancer=True,
            health_check_grace_period=Duration.seconds(60)
        )

        # Configure health check
        fargate_service.target_group.configure_health_check(
            path="/health",
            interval=Duration.seconds(30),
            timeout=Duration.seconds(5),
            healthy_threshold_count=2,
            unhealthy_threshold_count=3
        )

        # Allow ECS tasks to connect to RDS
        db_instance.connections.allow_from(
            fargate_service.service,
            ec2.Port.tcp(5432),
            "Allow ECS tasks to connect to RDS"
        )

        # Output the load balancer URL
        cdk.CfnOutput(self, "LoadBalancerDNS",
            value=fargate_service.load_balancer.load_balancer_dns_name,
            description="Load Balancer DNS"
        )

        cdk.CfnOutput(self, "ServiceURL",
            value=f"http://{fargate_service.load_balancer.load_balancer_dns_name}/count",
            description="Counter Service URL"
        )
