from fastapi import FastAPI , HTTPException
app=FastAPI()
@app.get("/health")
def get_health():
    raise HTTPException(status_code=500,detail="unhealthy")    
@app.get("/")
def get_version():
    return {"version":"3.0"}

