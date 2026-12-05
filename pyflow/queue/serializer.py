import json


def serialize_job(job):
    return json.dumps(job)


def deserialize_job(data):
    return json.loads(data)
