from typing import Optional, List
from fastapi import FastAPI, Depends , HTTPException
from sqlmodel import Field , Session , SQLModel ,  create_engine ,select

class Task(SQLModel, table=True):
  id: Optional[int]= Field(default=None, primary_key=True)
  title: str = Field(index=True)
  description:str
  is_complete: bool = Field(default=False)
  
  
sqlite_url = "sqlite:///database.db"
engine = create_engine(sqlite_url, echo=True)

def create_db_and_tables():
  SQLModel.metadata.create_all(engine)
  
def get_session():
  with Session (engine) as session:
    yield session  
    
app = FastAPI()

@app.on_event("startup")
def on_startup():
  create_db_and_tables()
  
  
@app.post("/taks/",response_model=Task)
def create_task(task: Task, session: Session = Depends(get_session)):
  session.add(task)
  session.commit()
  session.refresh(task)
  return task

@app.get("/tasks/", response_model=List[Task])
def read_tasks(session: Session = Depends(get_session)):
  tasks = session.exec(select(Task)).all()
  return tasks                      

@app.get("/")
def read_root():
  return {"message":"Task manager API is running !Go to /docs to test it."}
