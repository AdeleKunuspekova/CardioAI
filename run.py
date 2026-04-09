from agent import CardioAgent

agent = CardioAgent()
result = agent.run_from_docx("1.docx", llm_model="gpt-4o-mini")
print(result)
