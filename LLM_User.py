import os
from dotenv import load_dotenv
from openai import OpenAI
from typing import List,Dict

load_dotenv()

class HelloAgent:
    def __init__(self,model_id: str = None,api_key: str = None,base_url: str = None,timeout: int = 60):
        self.model_id = model_id or os.getenv("LLM_MODEL_ID")
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = base_url or os.getenv("LLM_BASE_URL")
        self.timeout = timeout or int(os.getenv("LLM_TIMEOUT"))

        if not all([self.model_id,self.api_key,self.base_url]):
            raise ValueError("model_id,api_key,base_url must be set")
        
        self.client = OpenAI(api_key=self.api_key ,
                            base_url=self.base_url , 
                            timeout=self.timeout
                        )
        
    def think(self, messages: List[Dict[str, str]], temperature: float = 0):
        print(f"🧠 正在调用 {self.model_id} 模型...")
        try:
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=messages,
                temperature=temperature,
                stream=True,
            )
            print("✅ 大语言模型响应成功:")
            collected_content = []
            for chunk in response:
                if chunk.choices and len(chunk.choices) > 0:
                    content = chunk.choices[0].delta.content or ""
                    print(content, end="", flush=True)
                    collected_content.append(content)
            
            print()
            return "".join(collected_content)
        except Exception as e:
            print(f"❌ 调用大语言模型失败: {e}")
            return ""
    
if __name__ == '__main__':
    try:
        llmClient = HelloAgent()
        exampleMessages = [
                        {"role": "system", "content": "You are a helpful assistant that writes Python code."},
                        {"role": "user", "content": "1+1等于多少"}
            ]
        print("--- 调用LLM ---")
        responseText = llmClient.think(exampleMessages)
        if responseText:
            print("\n\n--- 完整模型响应 ---")
        print(responseText)
    except ValueError as e:
        print(e)
        
