# Week 11 & 12 Assignment: Weather Client & Object Detection Server

## Part A: Week 11 Client (Streamlit)
**API Chosen:** Open-Meteo (`https://api.open-meteo.com/v1/forecast`)
**Parameters:** Latitude, Longitude, hourly temperature, precipitation probability, and relative humidity over a 3-day forecast.

**Architecture & Features:**
*   **Fetch & Parse:** The client fetches live data using `requests` and parses the nested JSON into a tidy Pandas DataFrame.
*   **Visualization:** Data is visualized using Streamlit line and bar charts.
*   **Caching:** Used `@st.cache_data(ttl=600)` so the UI remains snappy and avoids spamming the API when sliders are adjusted.
*   **Graceful Errors:** Separate `try/except` blocks for `Timeout`, `HTTPError`, and `RequestException` ensure the user gets a clean UI error message instead of a Python traceback.

---

## Part B: Week 12 Server (FastAPI + Hugging Face)
**Model:** Hugging Face `hustvl/yolos-tiny` (Object Detection)

**Architecture & Design Decisions:**
*   **The Contract:** Pydantic schemas (`Box`, `Detection`, `Detections`) were defined *before* the endpoint logic. The `Detections` response model includes `width`, `height`, `seconds`, and a list of detections, giving the client the metadata it needs.
*   **Load Once:** The Hugging Face processor and model are loaded at the module level, not inside the endpoint, so the server only takes the startup hit once.
*   **Two-Tier Validation (422 vs 400):**
    *   *Schema Validation (422):* A request with no file is rejected automatically by FastAPI because the endpoint requires `file: UploadFile`.
    *   *Custom Validation (400):* FastAPI cannot check if a file is actually an image. A custom `try/except UnidentifiedImageError` block catches text files and returns a `400 Bad Request`.

---

## Part B: Evidence & Screenshots

### 1. Health Check (`GET /health`)
*This shows the server successfully starting up and the `/health` endpoint returning a `200 OK`. The response confirms the model (`hustvl/yolos-tiny`) is loaded and ready, proving the "load once at startup" rule is working.*

![Health Check](screenshoots/1_health_check.png)

### 2. Successful Detection (`POST /detect` 200 OK)
*A successful `/predict` equivalent. An image is uploaded via multipart form-data, and the server returns a structured JSON response including metadata (`width`, `height`, `seconds`) and a list of detections with `label`, `score`, and bounding `box` coordinates.*

![Successful Detection](screenshoots/2_success_detect_p1.png)
![Successful Detection](screenshoots/2_success_detect_p2.png)

### 3. Schema Contract (OpenAPI Docs)
*The auto-generated Swagger UI showing the defined Pydantic schemas (`Detections`, `Detection`, `Box`). This proves the API contract was designed before the logic was written.*

![Schema Contract](screenshoots/3_schema_contract.png)

### 4. Graceful Error Handling (422 vs 400)
*A visual confirmation of the two tiers of validation. The `422 Unprocessable Entity` happens automatically because the schema requires a file. The `400 Bad Request` happens because of the custom code written to catch files that aren't actually images.*

![Error Handling UI](screenshoots/4_error_handling.png)

### 5. Uvicorn Server Log
*The terminal log proving the server handles requests gracefully without crashing. It shows a successful mix of `200 OK` responses, `422` schema rejections, and `400` custom validation rejections.*

![Server Log](screenshoots/5_Uvicorn_server_log.png)

### 6. Automated Test Script (`test_detect_submit.py`)
*The terminal output of the test script proving the endpoint works like a client. It shows a successful image inference (`200`), a missing file rejected by the schema (`422`), and a text file rejected by our custom logic (`400`), with the exact `detail` messages printed to the console.*

![Test Script Output](images/6_test_script.png)
