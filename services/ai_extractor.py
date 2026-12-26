import json
import httpx
import asyncio
from core.config import api_key, base_url, model_name,url, headers

SYSTEM_PROMPT = """你是一位资深的企业法务与采购审核专家。
请阅读用户提供的合同文本，提取关键信息并识别潜在的商业/法务风险。
你必须且只能返回一个合法的 JSON 对象，严禁输出任何多余的解释说明文字，JSON 必须严格包含以下 6 个键：
- "party_a"：字符串
- "party_b"：字符串
- "total_amount"：纯数字浮点数，请将把“万元”换算成具体数字、不要带货币符号或逗号，无金额填 0
- "payment_terms"：字符串（简明概括付款节点与账期）
- "risk_level":字符串，只能从 "高"、"中"、"低" 里三选一
- "risk_summary"：字符串列表（列出合同中存在的不平等条款、资金风险或隐蔽陷阱）
"""

def clean_json_text(raw_text):
    raw_text = raw_text.replace("```json", "")
    raw_text = raw_text.replace("```", "")
    raw_text = raw_text.strip()
    return raw_text

async def extract_contract_info(contract_text: str):
    if not api_key or not base_url or not model_name:
                print("错误：未读取到环境变量，请检查 .env 文件配置！")
                return None

    payload = {
            "model":model_name,
            "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": contract_text},
            ],
        }

    async with httpx.AsyncClient() as client:
         for attempt in range(1, 4):
                 try:
                     response = await client.post(url, headers=headers, json=payload, timeout=60)
                     if response.status_code == 200:
                         raw_content = response.json()["choices"][0]["message"]["content"]
                         clean_text = clean_json_text(raw_content)
                         try:
                             data = json.loads(clean_text)
                             print("解析成功")
                             return data
                         except json.JSONDecodeError as e:
                             print(f"解析失败，报错原因：{e}")
                     else:
                         print(f"报错原因：{response.status_code},{response.text}")
                         if response.status_code < 500 and response.status_code != 429:
                             return None
         
                 except Exception as e:
                     print(f" 网络请求失败：{e}")
                 if attempt < 3:
                     print(f"第 {attempt} 次失败，2 秒后重试...")
                     await asyncio.sleep(2)
         return None
                         
