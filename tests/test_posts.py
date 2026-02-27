import pytest
from pydantic import ValidationError

from base.models import Post, PostCreate

def test_get_posts_200_and_count_100(api):
    r = api.get("/posts")
    assert r.status_code == 200, f"Expected 200 OK, got {r.status_code}. Body: {r.text}"
    assert isinstance(r.json, list), f"Expected list, got {type(r.json)}"
    assert len(r.json) == 100, f"Expected 100 posts, got {len(r.json)}"

def test_get_posts_structure(api):
    r = api.get("/posts")
    assert r.status_code == 200, f"Expected 200 OK, got {r.status_code}. Body: {r.text}"

    for i, raw in enumerate(r.json[:5]):
        try:
            Post.model_validate(raw)
        except ValidationError as e:
            pytest.fail(f"Post schema validation failed at index {i}: {e}\nRaw: {raw}")

@pytest.mark.parametrize("post_id", [1, 50, 100])
def test_get_post_by_id(api, post_id):
    r = api.get(f"/posts/{post_id}")
    assert r.status_code == 200, f"Expected 200 OK for id={post_id}, got {r.status_code}. Body: {r.text}"
    post = Post.model_validate(r.json)
    assert post.id == post_id, f"Expected id={post_id}, got {post.id}"

def test_get_post_by_id_404_for_nonexistent(api):
    r = api.get("/posts/999999")
    assert r.status_code == 404, f"Expected 404, got {r.status_code}. Body: {r.text}"

def test_post_create_returns_201_and_echoes_data(api):
    payload = PostCreate(userId=1, title="Hello", body="World").model_dump()
    r = api.post("/posts", json_body=payload)
    assert r.status_code == 201, f"Expected 201 Created, got {r.status_code}. Body: {r.text}"
    assert isinstance(r.json, dict), f"Expected dict, got {type(r.json)}"

    assert r.json.get("userId") == payload["userId"], "userId mismatch in response"
    assert r.json.get("title") == payload["title"], "title mismatch in response"
    assert r.json.get("body") == payload["body"], "body mismatch in response"
    assert "id" in r.json, "Expected 'id' field in response"

def test_put_update_existing_post(api):
    post_id = 1
    update_payload = {"id": post_id, "userId": 1, "title": "Updated", "body": "Updated body"}
    r = api.put(f"/posts/{post_id}", json_body=update_payload)
    assert r.status_code in (200, 201), f"Expected 200 OK (or 201), got {r.status_code}. Body: {r.text}"
    assert r.json.get("id") == post_id, "Expected id preserved in response"
    assert r.json.get("title") == "Updated", "Expected updated title"
    assert r.json.get("body") == "Updated body", "Expected updated body"

def test_delete_post_returns_200(api):
    post_id = 1
    r = api.delete(f"/posts/{post_id}")
    assert r.status_code == 200, f"Expected 200 OK, got {r.status_code}. Body: {r.text}"