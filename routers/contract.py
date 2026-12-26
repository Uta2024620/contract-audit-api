from fastapi import APIRouter,HTTPException,UploadFile
from pydantic import ValidationError
from schemas.contract import ContractAuditResult
from services.ai_extractor import extract_contract_info

router = APIRouter(prefix="/api",tags=["合同审核"])

MOCK_CONTRACTS = [
    {"id":1,"file_name":"contract_1.txt","party_a":"星辰科技有限公司","total_amount":120000.00,"status":"已通过"},
    {"id":2,"file_name":"contract_2.txt","party_a":"未来智造集团","total_amount":580000.50,"status":"待审核"},
    {"id":3,"file_name":"contract_3.txt","party_a":"极光软件公司","total_amount":45000.00,"status":"待审核"},
]

@router.get("/contracts/{contract_id}")
async def get_contract(contract_id: int):
        for contract in MOCK_CONTRACTS:
            if contract["id"] == contract_id:
                return contract
        raise HTTPException(status_code=404, detail="合同不存在")

@router.get("/contracts")
async def list_contracts(status: str = None,limit: int = 10):
    results = MOCK_CONTRACTS
    if status:
        filtered = []
        for contract in MOCK_CONTRACTS:
            if contract["status"] == status:
                filtered.append(contract)
            results = filtered
    return results[:limit]

@router.post("/contracts/validate")
async def validate_contract(audit: ContractAuditResult):
     return {"message": "校验通过", "data": audit}

@router.post("/upload")
async def upload_file(file: UploadFile):
     if not file.filename.endswith(".txt"):
               raise HTTPException(status_code=400, detail="文件格式错误,只支持上传txt文件")
     raw_bytes = await file.read()
     content = raw_bytes.decode("utf-8")
     return {"filename": file.filename, "char_count": len(content), "preview": content[:100]}

@router.post("/contracts/analyze", response_model=ContractAuditResult)
async def analyze_contract(file: UploadFile):
     if not file.filename.endswith(".txt"):
                    raise HTTPException(status_code=400, detail="文件格式错误,只支持上传txt文件")
     raw_bytes = await file.read()
     try :
           content = raw_bytes.decode("utf-8")
     except UnicodeDecodeError as e:
           raise HTTPException(status_code=400, detail="文件编码错误,请检查文件编码是否为UTF-8")
     if not content.strip():
           raise HTTPException(status_code=400, detail="文件内容错误,请检查文件内容是否正确")
     data = await extract_contract_info(content)
     if data is None:
           raise HTTPException(status_code=502, detail="解析合同信息失败")
     data["file_name"] = file.filename
     try:
           contract_info = ContractAuditResult.model_validate(data)
     except ValidationError as e:
           raise HTTPException(status_code=502, detail=f"大模型输出格式不合规: {e}")
     return contract_info