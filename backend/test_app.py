from unittest.mock import patch, MagicMock
import pytest
import app as app_module


@pytest.fixture
def client():
    app_module.app.config['TESTING'] = True
    with app_module.app.test_client() as client:
        yield client


def test_missing_locations_returns_400(client):
    res = client.get('/api/route?from=Manila')
    assert res.status_code == 400
    assert res.get_json()['statuscode'] == 611


def test_invalid_route_type_returns_400(client):
    res = client.get('/api/route?from=Manila&to=Makati&routeType=teleport')
    assert res.status_code == 400
    assert 'Invalid route type' in res.get_json()['error']


def test_missing_api_key_returns_500(client, monkeypatch):
    monkeypatch.setattr(app_module, 'KEY', None)
    res = client.get('/api/route?from=Manila&to=Makati')
    assert res.status_code == 500
    assert 'missing the MapQuest API key' in res.get_json()['error']


@patch('app.requests.get')
def test_unauthorized_api_key_returns_500(mock_get, client, monkeypatch):
    monkeypatch.setattr(app_module, 'KEY', 'fake-key')
    mock_resp = MagicMock()
    mock_resp.status_code = 401
    mock_get.return_value = mock_resp

    res = client.get('/api/route?from=Manila&to=Makati')
    assert res.status_code == 500
    assert 'rejected the API key' in res.get_json()['error']


@patch('app.requests.get')
def test_unroutable_location_returns_422(mock_get, client, monkeypatch):
    monkeypatch.setattr(app_module, 'KEY', 'fake-key')
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {'info': {'statuscode': 402}}
    mock_get.return_value = mock_resp

    res = client.get('/api/route?from=Nowhere123&to=Mars')
    assert res.status_code == 422
    assert res.get_json()['statuscode'] == 402


@patch('app.requests.get')
def test_valid_route_returns_map_coordinates(mock_get, client, monkeypatch):
    monkeypatch.setattr(app_module, 'KEY', 'fake-key')
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        'info': {'statuscode': 0},
        'route': {
            'formattedTime': '00:25:00',
            'distance': 5.5,
            'locations': [
                {'latLng': {'lat': 14.5995, 'lng': 120.9842}},
                {'latLng': {'lat': 14.5547, 'lng': 121.0244}},
            ],
            'shape': {
                'shapePoints': [14.5995, 120.9842, 14.5770, 121.0040, 14.5547, 121.0244]
            },
            'legs': [
                {
                    'maneuvers': [
                        {'narrative': 'Head south on Taft Ave.', 'distance': 5.5}
                    ]
                }
            ],
        },
    }
    mock_get.return_value = mock_resp

    res = client.get('/api/route?from=Manila&to=Makati&routeType=fastest')
    assert res.status_code == 200

    body = res.get_json()
    assert body['origin_coords'] == [14.5995, 120.9842]
    assert body['destination_coords'] == [14.5547, 121.0244]
    assert body['shape_points'] == [
        [14.5995, 120.9842],
        [14.5770, 121.0040],
        [14.5547, 121.0244],
    ]
    assert len(body['maneuvers']) == 1