from pydantic import BaseModel, Field
from typing import Literal

class ContractAuditResult(BaseModel):
     file_name:str=Field(...,min_length=1,description="合同文件名")
     party_a:str=Field(...,description="甲方名称")
     party_b:str=Field(...,description="乙方名称")
     total_amount:float=Field(...,ge=0,description="合同金额")
     payment_terms:str=Field(...,description="付款期限")
     risk_level:Literal["高","中","低"]=Field(...,description="风险等级")
     risk_summary:list[str] = []