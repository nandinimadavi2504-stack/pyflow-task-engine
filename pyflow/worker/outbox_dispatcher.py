import time

from pyflow.database.repository import TaskRepository


class OutboxDispatcher:
    def __init__(self, app, poll_interval=2, batch_size=100):
        self.app = app
        self.repository = app.repository or TaskRepository()
        self.poll_interval = poll_interval
        self.batch_size = batch_size
        self.running = False

    def dispatch_once(self):
        events = self.repository.get_unpublished_events(
            limit=self.batch_size
        )

        published_count = 0

        for event in events:
            try:
                payload = event["payload"]

                self.app.queue.enqueue(
                    task_name=payload["task_name"],
                    args=payload.get("args", []),
                    kwargs=payload.get("kwargs", {}),
                    task_id=event["task_id"]
                )

                self.repository.mark_event_published(event["id"])
                published_count += 1

                print(
                    f"Published task: {event['task_id']}"
                )

            except Exception as error:
                print(
                    f"Failed to publish task "
                    f"{event['task_id']}: {error}"
                )

        return published_count

    def run_forever(self):
        self.running = True
        print("PyFlow Outbox Dispatcher started.")

        try:
            while self.running:
                published = self.dispatch_once()

                if published:
                    print(f"Published events: {published}")

                time.sleep(self.poll_interval)

        except KeyboardInterrupt:
            print("\nOutbox Dispatcher stopping...")

        finally:
            self.running = False
            print("Outbox Dispatcher stopped.")

    def stop(self):
        self.running = False
