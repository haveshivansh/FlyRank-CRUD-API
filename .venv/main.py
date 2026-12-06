from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

app = FastAPI(
    title="FlyRank Task API",
    description="A simple To-Do List CRUD API built using Python and FastAPI.",
    version="1.0.0"
)

# In-memory storage
tasks = [
    {"id": 1, "title": "Learn Python", "done": False},
    {"id": 2, "title": "Learn FastAPI", "done": False},
    {"id": 3, "title": "Complete FlyRank Assignment", "done": True}
]

# Root Endpoint
@app.get("/", summary="API Information")
def home():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

# Health Endpoint
@app.get("/health", summary="Health Check")
def health_check():
    return {"status": "ok"}

# Get All Tasks
@app.get("/tasks", summary="Get All Tasks")
def get_tasks():
    return tasks

# Get Single Task
@app.get("/tasks/{task_id}", summary="Get Task by ID")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"}
    )

# Create New Task
@app.post("/tasks", status_code=201, summary="Create New Task")
async def create_task(request: Request):
    try:
        data = await request.json()
    except Exception:
        data = None

    if not isinstance(data, dict):
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid request body"}
        )

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Title is required"}
        )

    new_id = max([task["id"] for task in tasks], default=0) + 1

    new_task = {
        "id": new_id,
        "title": title.strip(),
        "done": False
    }

    tasks.append(new_task)

    return new_task

# Update Task
@app.put("/tasks/{task_id}", summary="Update Existing Task")
async def update_task(task_id: int, request: Request):

    task = next(
        (t for t in tasks if t["id"] == task_id),
        None
    )

    if task is None:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"}
        )

    try:
        data = await request.json()
    except Exception:
        data = None

    if not isinstance(data, dict) or not data:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid or empty request body"}
        )

    if "title" not in data and "done" not in data:
        return JSONResponse(
            status_code=400,
            content={"error": "Provide title or done"}
        )

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return JSONResponse(
                status_code=400,
                content={"error": "Invalid title"}
            )

    if "done" in data:
        if not isinstance(data["done"], bool):
            return JSONResponse(
                status_code=400,
                content={"error": "Done must be true or false"}
            )

    if "title" in data:
        task["title"] = data["title"].strip()

    if "done" in data:
        task["done"] = data["done"]

    return task

# Delete Task
@app.delete("/tasks/{task_id}", status_code=204, summary="Delete Task")
def delete_task(task_id: int):

    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return Response(status_code=204)

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"}
    )