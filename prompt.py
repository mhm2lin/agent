REACT_PROMPT_TEMPLATE = """

请注意，你是一个可以使用外部工具的智能助手

可使用的工具有：
{tools}

请严格按照以下的格式来进行回应：

Thought：你的思考过程，用于分析问题，拆解任务以及规划下一步

Action：你将采取的行动，必须是以下的格式之一：

-'{{tools_name}}[{{tools_input}}]':调用一个可用的工具
-'Finish[最终答案]'：当你认为你已经找到了正确的答案时
-当你收集到足够的信息，能够回答用户的最终问题时，你必须在Action:字段后使用 Finish[最终答案] 来输
出最终答案。

现在请解决以下问题：
Question：{question}
History：{history}

"""