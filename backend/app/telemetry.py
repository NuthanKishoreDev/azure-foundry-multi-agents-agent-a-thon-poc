import json
import logging
from contextlib import contextmanager
from contextvars import ContextVar
from time import perf_counter

from opentelemetry import metrics, trace

request_id = ContextVar('request_id', default='-')
log = logging.getLogger('service_desk')
tracer = trace.get_tracer('service_desk')
meter = metrics.get_meter('service_desk')
duration = meter.create_histogram('service_desk.duration', unit='ms')
scores = meter.create_histogram('service_desk.confidence', unit='1')
errors = meter.create_counter('service_desk.errors')


def configure(connection_string):
    if not log.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter('%(message)s'))
        log.addHandler(handler)
    log.setLevel(logging.INFO)
    if connection_string:
        from azure.identity import DefaultAzureCredential
        from azure.monitor.opentelemetry import configure_azure_monitor
        configure_azure_monitor(connection_string=connection_string, credential=DefaultAzureCredential(),
                                logger_name='service_desk', enable_live_metrics=False,
                                instrumentation_options={'azure_sdk': {'enabled': False}, 'requests': {'enabled': False},
                                                         'urllib3': {'enabled': False}, 'fastapi': {'enabled': False}})
    log.propagate = False


def event(name, **fields):
    data = {'event': name, 'request_id': request_id.get(), **fields}
    if name == 'agent.confidence':
        scores.record(fields['confidence'], {'agent': fields['agent']})
    if name.endswith('.error'):
        errors.add(1, {'operation': name})
    log.log(logging.ERROR if name.endswith('.error') else logging.INFO, json.dumps(data), extra=data)


@contextmanager
def timed(name, **labels):
    start = perf_counter()
    with tracer.start_as_current_span(name, attributes=labels, record_exception=False, set_status_on_exception=False) as span:
        try:
            yield
        except Exception as exc:
            span.set_status(trace.Status(trace.StatusCode.ERROR))
            event(name + '.error', error_type=type(exc).__name__, **labels)
            raise
        finally:
            ms = round((perf_counter() - start) * 1000, 2)
            duration.record(ms, {'operation': name, **labels})
            event(name, duration_ms=ms, **labels)
