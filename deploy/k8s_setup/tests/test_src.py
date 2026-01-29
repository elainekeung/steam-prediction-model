from fastapi.testclient import TestClient
import random
from src.main import app

client = TestClient(app)


def test_health():
    with TestClient(app) as lifespanned_client:
        response = lifespanned_client.get("/lab/health")
        assert response.status_code == 200
        
def test_health_extra_lifespanned_client():
    # test health with useless stuff
    with TestClient(app) as lifespanned_client:
        response = lifespanned_client.get('/lab/health?name=aaa')
        assert response.status_code == 200

def test_hello_lifespanned_client():
    # test normal hello
    with TestClient(app) as lifespanned_client:
        param = 'name'
        value = 'bob'
        response = lifespanned_client.get(f'/lab/hello?{param}={value}')
        assert response.status_code == 200
    
def test_hello_bad_lifespanned_client():
    # test hello without param
    with TestClient(app) as lifespanned_client:
        response = lifespanned_client.get('/lab/hello')
        assert response.status_code == 422

def test_hello_typo_lifespanned_client():
    # test hello with name misspelled
    with TestClient(app) as lifespanned_client:
        param = 'bob'
        value = 'bob'
        response = lifespanned_client.get(f'/lab/hello?{param}={value}')
        assert response.status_code == 422
    
def test_root_lifespanned_client():
    # test root
    with TestClient(app) as lifespanned_client:
        response = lifespanned_client.get('/')
        assert response.status_code == 404
    
def test_docs_lifespanned_client():
    # test docs
    with TestClient(app) as lifespanned_client:
        response = lifespanned_client.get('/lab/docs')
        assert response.status_code == 200
    
def test_json_lifespanned_client():
    # test json
    with TestClient(app) as lifespanned_client:
        response = lifespanned_client.get('/lab/openapi.json')
        assert response.status_code == 200

def test_post_predict_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        data = {
            "MedInc": 1,
            "HouseAge": 1,
            "AveRooms": 3,
            "AveBedrms": 3,
            "Population": 3,
            "AveOccup": 5,
            "Latitude": 1,
            "Longitude": 1,
        }
        response = lifespanned_client.post(
            "/lab/predict",
            json=data,
        )
        assert response.status_code == 200
        assert isinstance(response.json()["prediction"], float)

def test_bad_latitude_lifespanned_client():
    # Define the JSON payload
    with TestClient(app) as lifespanned_client:
        case = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 100,
            "Longitude": 8,
        }

        # Send the POST request to the /lab/predict endpoint
        response = lifespanned_client.post("/lab/predict", json=case)

        # Assert that the request was successful (status code 200)
        assert response.status_code == 422

def test_bad_longitude_lifespanned_client():
    # Define the JSON payload
    with TestClient(app) as lifespanned_client:
        case = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
            "Longitude": 190
        }

        # Send the POST request to the /lab/predict endpoint
        response = lifespanned_client.post("/lab/predict", json=case)

        # Assert that the request was successful (status code 200)
        assert response.status_code == 422

def test_missing_val_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        case = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "Latitude": 7,
            "Longitude": 8,
        }
        response = lifespanned_client.post("/lab/predict", json=case)
        assert response.status_code == 422

def test_extra_val_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        case = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
            "Longitude": 8,
            "Extra":0
        }

        response = lifespanned_client.post("/lab/predict", json=case)
        assert response.status_code == 422
        
def test_bulk_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        case = {"houses": [
                    {
                        "MedInc": 1,
                        "HouseAge": 2,
                        "AveRooms": 3,
                        "AveBedrms": 4,
                        "Population": 5,
                        "AveOccup": 6,
                        "Latitude": 7,
                        "Longitude": 8
                    },
                    {
                        "MedInc": 2,
                        "HouseAge": 3,
                        "AveRooms": 4,
                        "AveBedrms": 5,
                        "Population": 6,
                        "AveOccup": 7,
                        "Latitude": 8,
                        "Longitude": 9
                    }
                ]
            }
        response = lifespanned_client.post("/lab/bulk-predict", json=case)

        assert response.status_code == 200
            
def test_bulk_bad_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        case = {"houses": [
                    {
                        "MedInc": 1,
                        "HouseAge": 2,
                        "AveRooms": 3,
                        "AveBedrms": 4,
                        "Population": 5,
                        "AveOccup": 6,
                        "Latitude": 7,
                        "Longitude": 8,
                        "Extra":0
                    },
                    {
                        "MedInc": 2,
                        "HouseAge": 3,
                        "AveRooms": 4,
                        "AveBedrms": 5,
                        "Population": 6,
                        "AveOccup": 7,
                        "Latitude": 8,
                        "Longitude": 9,
                        "Extra":1
                    }
                ]
            }

        response = lifespanned_client.post("/lab/bulk-predict", json=case)

        assert response.status_code == 422
            
def test_bulk_bad_longitude_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        case = {"houses": [
                    {
                        "MedInc": 1,
                        "HouseAge": 2,
                        "AveRooms": 3,
                        "AveBedrms": 4,
                        "Population": 5,
                        "AveOccup": 6,
                        "Latitude": 7,
                        "Longitude": 190
                    },
                    {
                        "MedInc": 1,
                        "HouseAge": 2,
                        "AveRooms": 3,
                        "AveBedrms": 4,
                        "Population": 5,
                        "AveOccup": 6,
                        "Latitude": 7,
                        "Longitude": 8,
                    }
                ]
            }

        response = lifespanned_client.post("/lab/bulk-predict", json=case)
        assert response.status_code == 422
            
# Can I change the order of the message sent to the API?
# Python 3.7+ all dicts are ordered
# If we shuffle the keys then we have a new dict with the same data and should get the same prediction
def test_predict_order_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        base_message = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
            "Longitude": 8,
        }
        keys = list(base_message)
        # shuffle with a seed
        random.Random(42).shuffle(keys)

        # create new dictionary
        shuffled_message = {}
        for key in keys:
            shuffled_message[key] = base_message[key]

        # make sure the messages are not the same
        assert shuffled_message.keys != base_message.keys

        response_base = client.post(
            "/lab/predict",
            json=base_message,
        )
        response_shuffled = lifespanned_client.post(
            "/lab/predict",
            json=shuffled_message,
        )
        # compare predictions
        assert response_base.json()["prediction"] == response_shuffled.json()["prediction"]


# Add an extraneous feature
# Since we used pydantic.Extra.forbid this will return a 422 value_error.extra
def test_predict_extra_feature_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        data = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
            "Longitude": 8,
            "ExtraFeature": -1,
        }

        response = lifespanned_client.post(
            "/lab/predict",
            json=data,
        )

        assert response.status_code == 422
        assert response.json()["detail"] == [
            {
                "type": "extra_forbidden",
                "loc": ["body", "ExtraFeature"],
                "msg": "Extra inputs are not permitted",
                "input": -1,
            }
        ]


# Remove a feature
# pydantic should error since we're missing values
# This means our imputer actually never does anything
def test_predict_missing_feature_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        data = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
        }

        response = lifespanned_client.post(
            "/lab/predict",
            json=data,
        )

        assert response.status_code == 422
        assert response.json()["detail"] == [
            {
                "type": "missing",
                "loc": ["body", "Longitude"],
                "msg": "Field required",
                "input": {
                    "MedInc": 1,
                    "HouseAge": 2,
                    "AveRooms": 3,
                    "AveBedrms": 4,
                    "Population": 5,
                    "AveOccup": 6,
                    "Latitude": 7,
                },
            }
        ]


# When we send both extra and missing features what happens?
# We get a message for each field that fails validation and have a list of errors returned
def test_predict_missing_and_extra_feature_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        data = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": 3,
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
            "ExtraFeature": 9,
        }

        response = lifespanned_client.post(
            "/lab/predict",
            json=data,
        )

        assert response.status_code == 422
        assert response.json()["detail"] == [
            {
                "type": "missing",
                "loc": ["body", "Longitude"],
                "msg": "Field required",
                "input": {
                    "MedInc": 1,
                    "HouseAge": 2,
                    "AveRooms": 3,
                    "AveBedrms": 4,
                    "Population": 5,
                    "AveOccup": 6,
                    "Latitude": 7,
                    "ExtraFeature": 9,
                },
            },
            {
                "type": "extra_forbidden",
                "loc": ["body", "ExtraFeature"],
                "msg": "Extra inputs are not permitted",
                "input": 9,
            },
        ]


# If we send in a bad type do we fail validation?
# here we see a string should have been a float
def test_predict_bad_type_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        data = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": "I am wrong",
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
            "Longitude": 8,
        }

        response = lifespanned_client.post(
            "/lab/predict",
            json=data,
        )

        assert response.status_code == 422
        assert response.json()["detail"] == [
            {
                "type": "float_parsing",
                "loc": ["body", "AveRooms"],
                "msg": "Input should be a valid number, unable to parse string as a number",
                "input": "I am wrong",
            }
        ]


# If we send a string value that can be coersed we should be fine
# the network is sending over the message as a string which gets parsed
# So everything is a string at some point but is validated on data instantiation
# This is called deserialization
def test_predict_bad_type_only_in_format_lifespanned_client():
    with TestClient(app) as lifespanned_client:
        data = {
            "MedInc": 1,
            "HouseAge": 2,
            "AveRooms": "3",
            "AveBedrms": 4,
            "Population": 5,
            "AveOccup": 6,
            "Latitude": 7,
            "Longitude": 8,
        }

        response = lifespanned_client.post(
            "/lab/predict",
            json=data,
        )

        print(response.json())
        assert response.status_code == 200
        assert isinstance(response.json()["prediction"], float)