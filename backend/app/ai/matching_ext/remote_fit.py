"""Score remote preference alignment between candidate and job."""


def remote_alignment(prefers_remote: bool, job_is_remote: bool) -> float:
    if not prefers_remote:
        return 100.0
    return 100.0 if job_is_remote else 45.0
