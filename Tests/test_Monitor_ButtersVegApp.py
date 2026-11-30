from Code.ButtersVegApp import app, RequestCount, RequestDuration


def test_MetricsEndpoint():
    with app.test_client() as Client:
        Response = Client.get("/metrics")

        assert Response.status_code == 200
        assert "text/plain" in Response.content_type
        assert b"butters_veg_http_requests" in Response.data
        assert b"butters_veg_http_request_duration_seconds" in Response.data


def test_RequestCounter():
    with app.test_client() as Client:
        Counter = RequestCount.labels("GET", "404")
        Before = Counter._value.get()

        Response = Client.get("/not-found")

        assert Response.status_code == 404
        assert Counter._value.get() == Before + 1


def test_RequestDuration():
    with app.test_client() as Client:
        Before = RequestDuration._sum.get()

        Client.get("/not-found")

        assert RequestDuration._sum.get() > Before


def test_MetricsExcludedFromRequestCount():
    with app.test_client() as Client:
        Counter = RequestCount.labels("GET", "200")
        Before = Counter._value.get()

        Client.get("/metrics")

        assert Counter._value.get() == Before