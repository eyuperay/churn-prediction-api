from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


app = FastAPI(
    title="Churn Prediction Dashboard"
)


# ============================================================
# Static Files
# ============================================================
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# ============================================================
# Jinja2 Templates
# ============================================================
templates = Jinja2Templates(
    directory="templates"
)


# ============================================================
# Dashboard
# ============================================================
@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# ============================================================
# Health Check
# ============================================================
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }