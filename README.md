Part A: Week 11 Client

API Chosen: Open-Meteo (https://api.open-meteo.com/v1/forecast)

Parameters: Latitude/Longitude, hourly temperature, precipitation probability, and humidity over a 3-day forecast.

Architecture: The client fetches live data using requests, parses the nested JSON into a tidy Pandas DataFrame, and visualizes it using Streamlit line and bar charts.

Caching & Error Handling: I used @st.cache_data(ttl=600) so the UI is snappy and doesn't spam the API. I wrote separate try/except blocks for Timeout, HTTPError, and RequestException so the user gets a graceful UI error instead of a Python traceback if the network fails or the coordinates are invalid.

Part B: Week 12 Server

Model: Hugging Face hustvl/yolos-tiny (Object Detection).

Architecture (The Contract): I defined the Pydantic schemas (Box, Detection, Detections) before writing the endpoint logic. The Detections response model includes width, height, seconds, and a list of detections, giving the client the metadata it needs (like knowing if the model is slow vs. the network).

Validation (422 vs 400):

Schema Validation (422): A request with no file is rejected automatically by FastAPI because my endpoint requires file: UploadFile.

Custom Validation (400): FastAPI cannot check if a file is actually an image. I wrote a custom try/except UnidentifiedImageError block to catch text files and return a 400 Bad Request.

Load Once: The Hugging Face processor and model are loaded at the module level, not inside the endpoint, so the server only takes the 2-second load hit once at startup.
