from ToolExecutor import ToolExecutor
from LLM_User import HelloAgent
from prompt import REACT_PROMPT_TEMPLATE
import re
from search import search

class ReActAgent:
    def __init__(self,LLM_client,tools_exector,max_step):
        self.LLM_client = LLM_client
        self.tools_exector = tools_exector
        self.max_step = max_step
        self.history = []
        search_description = "一个网页搜索引擎。当你需要回答关于时事、事实以及在你的知识库中找不到的信息时，应使用此工具。"
        self.tools_exector.registerTool("Search", search_description, search)


    def run(self,question):
        self.history = []
        current_step = 0
        while current_step < self.max_step:
            current_step += 1
            print(f"--- 第 {current_step} 步 ---")

            tools_des = self.tools_exector.getAvailableTools()
            history_str = "\n".join(self.history)
            prompt = REACT_PROMPT_TEMPLATE.format(
                tools = tools_des,
                question = question,
                history = history_str,
            )

            messages = [
                {"role":"user","content":prompt}
                ]
            respose_text = self.LLM_client.think(messages)

            if not respose_text:
                print("错误:LLM未能返回有效响应。")
                break

            thought, action = self._parse_output(respose_text)
            if thought:
                print(f"思考：",{thought})
            if not action:
                print("警告，未采取有效行动")
                break 
            
            if action.startswith("Finish"):
                final_answer = re.match(r"Finish\[(.*)\]", action).group(1)
                #这个地方加group(1)是第一个捕获组，如果是group（0）则是完整的输出
                print(f"🎉 最终答案: {final_answer}")
                return final_answer
        
            tool_name, tool_input = self._parse_action(action)
            if not tool_name or not tool_input:
                # ... 处理无效Action格式 ...
                continue
            print(f"🎬 行动: {tool_name}[{tool_input}]")
            
            tool_function = self.tools_exector.getTool(tool_name)
            if not tool_function:
                observation = f"错误:未找到名为 '{tool_name}' 的工具。"
            else:
                observation = tool_function(tool_input) # 调用真实工具
            print(f"👀 观察: {observation}")
            # 将本轮的Action和Observation添加到历史记录中
            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")
        print("已达到最大步数，流程终止。")
        return None

    def _parse_output(self, text: str):
        """
        解析LLM的输出，提取Thought和Action。
        """
        # Thought: 匹配到 Action: 或文本末尾
        thought_match = re.search(r"Thought[：:]\s*(.*?)(?=\nAction[：:]|$)", text, re.DOTALL)
        # Action: 匹配到文本末尾
        action_match = re.search(r"Action[：:]\s*(.*?)(?=\nAction[：:]|$)", text, re.DOTALL)
        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    def _parse_action(self, action_text: str):
        r"""
        解析Action字符串，提取工具名称和输入。
        - (\w+) - 捕获组1：工具名称

        - \w - 单词字符（a-z, A-Z, 0-9, _）
        - + - 一个或多个
        - (.*) - 捕获组2：工具参数

        - . - 任意字符（配合 re.DOTALL 包括换行符）
        - * - 零个或多个（贪婪模式）
        """
        match = re.match(r"(\w+)\[(.*)\]", action_text, re.DOTALL)
        if match:
            return match.group(1), match.group(2)
        return None, None



if __name__ == '__main__':
    
    

    RAA = ReActAgent(HelloAgent(),ToolExecutor(),5)
    question = "沈阳今天的天气如何？"
    RAA.run(question)
