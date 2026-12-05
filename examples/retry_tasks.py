from pyflow import PyFlow

app = PyFlow("retry_demo")

attempts = 0


@app.task(max_retries=3, retry_delay=1)
def flaky_task():
    global attempts
    attempts += 1

    print(f"Attempt number: {attempts}")

    if attempts < 3:
        raise ValueError("Temporary error occurred!")

    return "Success on third attempt!"


if __name__ == "__main__":
    print("Retry test task registered.")
