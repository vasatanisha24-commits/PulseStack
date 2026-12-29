DEFAULT_FAILURE_THRESHOLD = 2
MAX_FAILURE_THRESHOLD = 10


def should_raise_alert(failure_count, threshold, already_alerted=False):
    if type(threshold) is not int or not 1 <= threshold <= MAX_FAILURE_THRESHOLD:
        raise ValueError('Threshold must be an integer from 1 to 10')
    if type(failure_count) is not int or failure_count < 0:
        raise ValueError('Invalid consecutive failure count')
    return not already_alerted and failure_count >= threshold
