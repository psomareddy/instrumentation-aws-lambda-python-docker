import json
import logging
from opentelemetry.instrumentation.botocore import BotocoreInstrumentor
from opentelemetry.instrumentation.aws_lambda import AwsLambdaInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Configure the Resource associated with your service
resource = Resource.create()

# Create a TracerProvider
tracer_provider = TracerProvider(resource=resource)

# Add a span processor with an OTLP exporter
tracer_provider.add_span_processor(
    SimpleSpanProcessor(
        OTLPSpanExporter()
    )
)

# Set the global TracerProvider
trace.set_tracer_provider(tracer_provider)

# Get a Tracer instance
tracer = trace.get_tracer(__name__)

# Enable instrumentation
BotocoreInstrumentor().instrument()

# See python sdk docs at https://opentelemetry.io/docs/languages/python/instrumentation/

def lambda_handler(event, context):
    logger.info(f'Calling out to my pie handler v2')
    current_span = trace.get_current_span()
    current_span.set_attribute("operation.name", "doing work!")
    current_span.add_event("testing it!")
    do_work()
    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "message": "hello world",
            }
        ),
    }

@tracer.start_as_current_span("do_work")
def do_work():
    logger.info(f'do work')

AwsLambdaInstrumentor().instrument()