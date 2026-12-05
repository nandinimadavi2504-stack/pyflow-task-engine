import time


class WorkerMonitor:
    def __init__(self, app, interval=15):
        self.app = app
        self.interval = interval
        self.running = False

    def monitor_once(self):
        worker_status = self.app.queue.monitor_workers()

        print("\nWorker Monitoring Report:")
        for worker_id, details in worker_status.items():
            print(
                f"Worker: {worker_id} | "
                f"Status: {details['status']} | "
                f"Processing jobs: {details['pending_jobs']}"
            )

        recovered = self.app.queue.recover_all_inactive_workers()

        if recovered:
            print(f"Recovered jobs: {recovered}")
        else:
            print("No inactive worker jobs to recover.")

        return recovered

    def run_forever(self):
        self.running = True
        print("PyFlow Worker Monitor started.")

        try:
            while self.running:
                self.monitor_once()
                time.sleep(self.interval)
        except KeyboardInterrupt:
            print("\nWorker Monitor stopping...")
        finally:
            self.running = False
            print("PyFlow Worker Monitor stopped.")

    def stop(self):
        self.running = False
