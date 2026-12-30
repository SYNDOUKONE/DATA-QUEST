from app.catalog_data import SCHOOL_SPECS
from tests.test_learning import auth_headers


def test_complete_part4_catalog_is_published(client):
    headers = auth_headers(client)
    response = client.get("/api/learning/schools", headers=headers)
    assert response.status_code == 200
    schools = {school["slug"]: school for school in response.json()}
    assert set(schools) == {spec["slug"] for spec in SCHOOL_SPECS}

    for spec in SCHOOL_SPECS:
        path_response = client.get(f"/api/learning/paths/{spec['path_slug']}", headers=headers)
        assert path_response.status_code == 200
        path = path_response.json()
        modules = [module for course in path["courses"] for module in course["modules"]]
        assert [module["title"] for module in modules] == spec["modules"]
        assert path["lesson_count"] == len(spec["modules"])
        assert all(module["lessons"] for module in modules)

        first_module = modules[0]
        lesson_response = client.get(f"/api/learning/lessons/{first_module['lessons'][0]['id']}", headers=headers)
        assert lesson_response.status_code == 200
        assert lesson_response.json()["exercises"]
