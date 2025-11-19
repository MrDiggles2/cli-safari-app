#!/usr/bin/env python3
import aws_cdk as cdk
from stacks.counter_stack import CounterStack

app = cdk.App()

CounterStack(app, "CounterStack",
    env=cdk.Environment(
        account=app.node.try_get_context("account"),
        region=app.node.try_get_context("region") or "us-east-1"
    ),
    description="Flask Counter Service with RDS Postgres"
)

app.synth()
