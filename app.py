from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

from module1_auto_tagger import generate_tagging
from module3_impact_report import generate_impact_report

app = FastAPI(title="Sustainable AI Analyzer")

# Serve static files (HTML, CSS, JS)
app.mount("/web", StaticFiles(directory="web", html=True), name="web")

class ProductInput(BaseModel):
    name: str
    description: str = ""

class ImpactInput(BaseModel):
    order_items: list[dict]
    order_total_qty: int | None = None

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("web/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/tag_product")
async def tag_product(input: ProductInput):
    try:
        result = generate_tagging(input.name, input.description)
        if "error" in result:
            raise HTTPException(400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(500, detail=str(e))

@app.post("/generate_impact")
async def gen_impact(input: ImpactInput):
    try:
        result = generate_impact_report(input.order_items, input.order_total_qty)
        if "error" in result:
            raise HTTPException(400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)