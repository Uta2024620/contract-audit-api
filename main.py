from fastapi import FastAPI
from routers.contract import router
app = FastAPI(title="企业合同AI智能审核后端")
app.include_router(router)






     
     



