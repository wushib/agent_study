
class AgentState:
    def __init__(self):
        self.messages = []

        # Runtime State
        self.status = "idle"
        self.iteration = 0
        self.current_task = None
        self.error = None
        self.interrupted = False


class Agent:
    def __init__(self, llm):
        self.llm = llm
        self.state = AgentState()

    def run(self, user_input):

        state = self.state

        state.status = "running"
        state.current_task = user_input
        state.error = None
        state.interrupted = False
        state.iteration += 1

        try:
            state.messages.append({
                "role": "user",
                "content": user_input
            })

            response = self.llm(state.messages)

            state.messages.append({
                "role": "assistant",
                "content": response
            })

            state.status = "finished"

            return response

        except Exception as e:
            state.error = str(e)
            state.status = "failed"
            raise


import llm_client


def real_llm(messages):
    response = llm_client.generate(messages)
    return response.output_text



agent = Agent(real_llm)

try:
    result = agent.run("解释什么是 Agent Harness")
    print("Result:", result)

except Exception as e:
    print("捕获异常:", e)


print("Status:", agent.state.status)
print("Iteration:", agent.state.iteration)
print("Current Task:", agent.state.current_task)
print("Error:", agent.state.error)
print("Interrupted:", agent.state.interrupted)
