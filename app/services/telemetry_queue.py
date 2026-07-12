from queue import Queue

telemetry_queue: Queue[dict] = Queue(maxsize=10000)

def put_telemetry(data: dict) -> None:
    telemetry_queue.put(data)


def get_telemetry_batch(max_batch_size: int) -> list[dict]:
    batch = []

    while len(batch) < max_batch_size and not telemetry_queue.empty():
        item = telemetry_queue.get()
        batch.append(item)

    return batch