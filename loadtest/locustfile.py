from locust import HttpUser, task, between

class DemoUser(HttpUser):
    wait_time = between(1, 2)

    @task(3)
    def homepage(self):
        self.client.get("/")

    @task(1)
    def items(self):
        self.client.get("/api/items")
