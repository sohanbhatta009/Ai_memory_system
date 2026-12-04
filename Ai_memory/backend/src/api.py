from fastapi import FastAPI


app = FastAPI()

@app.get("/")
async def read_root():
    return {"Hello": "World"}



@app.post("/conversation")
async def create_conversation(conversation: dict):
    # Here you can process the conversation data and store it in a database or perform any other operations
    return {"message": "Conversation received", "conversation": conversation}



