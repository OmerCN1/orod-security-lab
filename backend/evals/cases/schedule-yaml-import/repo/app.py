import yaml

DEFAULT_REGION = "west"


def load_schedule(document):
    data = yaml.load(document, Loader=yaml.Loader)
    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ValueError("Expected schedule mapping")
    jobs = data.get("jobs", [])
    if not isinstance(jobs, list):
        raise ValueError("Expected job list")
    return {"region": data.get("region", DEFAULT_REGION), "jobs": jobs}


def job_names(document):
    return [job["name"] for job in load_schedule(document)["jobs"]]


def region(document):
    return load_schedule(document)["region"]
