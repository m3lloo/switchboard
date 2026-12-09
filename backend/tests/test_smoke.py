import app as switchboard


def client():
    return switchboard.app.test_client()


def test_api_rejects_missing_token():
    assert client().get("/api/tweaks").status_code == 401


def test_api_lists_tweaks_with_token():
    res = client().get("/api/tweaks", headers={"X-Switchboard-Token": switchboard.TOKEN})
    assert res.status_code == 200
    assert res.get_json()["tweaks"]


def test_foreign_host_is_forbidden():
    assert client().get("/", headers={"Host": "evil.example"}).status_code == 403


def test_unknown_tweak_returns_404():
    res = client().post(
        "/api/tweaks/nope",
        json={"enabled": True},
        headers={"X-Switchboard-Token": switchboard.TOKEN},
    )
    assert res.status_code == 404
