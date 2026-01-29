import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI, Query
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from joblib import load
from redis import asyncio
from pydantic import (
    BaseModel,
    ValidationError,
    ValidationInfo,
    field_validator,
    ConfigDict,
    Field
)
import numpy as np

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
model = None

#LOCAL_REDIS_URL = "redis://127.0.0.1"

@asynccontextmanager
async def lifespan_mechanism(app: FastAPI):
    logger.info("Starting up Lab3 API")

    # Load the Model on Startup
    global model
    if os.path.exists("model_pipeline.pkl"):
        model = load("model_pipeline.pkl")
    else: 
        model = load('../model_pipeline.pkl')

    # Load the Redis Cache
    HOST_URL = os.getenv("REDIS_URL", "redis://127.0.0.1/0")  # replace this according to the Lab Requirements
    redis = asyncio.from_url(HOST_URL, encoding="utf8", decode_responses=True)

    # We initialize the connection to Redis and declare that all keys in the
    # database will be prefixed with w255-cache-predict. Do not change this
    # prefix for the submission.
    FastAPICache.init(RedisBackend(redis), prefix="w255-cache-prediction")

    yield
    # We don't need a shutdown event for our system, but we could put something
    # here after the yield to deal with things during shutdown
    logger.info("Shutting down Lab3 API")


# initialize
sub_application_housing_predict = FastAPI(lifespan=lifespan_mechanism)

# pydantic
class House(BaseModel):
    """Data model to parse the request body JSON."""

    model_config = ConfigDict(extra="forbid")

    MedInc: float = Field(ge=0)
    HouseAge: float
    AveRooms: float
    AveBedrms: float
    Population: float
    AveOccup: float
    Latitude: float
    Longitude: float

    @field_validator("Latitude")
    @classmethod
    def valid_latitude(cls, v: float) -> float:
        if -90 < v < 90:
            return v
        else:
            raise ValueError("Invalid value for Latitude")

    @field_validator("Longitude")
    @classmethod
    def valid_longitude(cls, v: float) -> float:
        if -180 < v < 180:
            return v
        else:
            raise ValueError("Invalid value for Longitude")

    def to_np(self):
        return np.array(list(vars(self).values())).reshape(1, 8)
    
class HouseList(BaseModel):
    """model for a list of the singular house model"""
    model_config = ConfigDict(extra="forbid")
    houses: list[House]
    def to_np_list(self):
        return np.array([list(house.dict().values()) for house in self.houses])

class Prediction(BaseModel):
    """model to check if the returned prediction is a float"""
    prediction: float
    
class PredictionList(BaseModel):
    """model to check if the returned prediction is a list of floats"""
    predictions: list[float]

# endpoints
@sub_application_housing_predict.get("/health")
async def health():
    return {"time": datetime.now().isoformat()}

@sub_application_housing_predict.get("/hello")
async def hello(name: str = Query(...)):
    return {"message": f"Hello {name}"}

@sub_application_housing_predict.post("/predict", response_model=Prediction)
@cache()
async def predict(house: House):
    x = house.to_np()
    output = model.predict(x)
    return_val = Prediction(prediction=output)
    return return_val

@sub_application_housing_predict.post("/bulk-predict", response_model=PredictionList)
@cache()
async def multi_predict(houses: HouseList):
    x = houses.to_np_list()
    output = model.predict(x)  
    return_val = PredictionList(predictions=output.tolist())
    return return_val
