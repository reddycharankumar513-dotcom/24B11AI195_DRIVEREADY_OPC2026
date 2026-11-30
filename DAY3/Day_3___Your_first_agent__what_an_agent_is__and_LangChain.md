Ai Agents Workshop · Level 2 Single agent · Day 3 (session 1 of 3)

# Your first agent: what an agent is, and LangChain

A chatbot *talks*. An agent *gets things done*. Today you learn what turns a chatbot into an agent, how an agent thinks in a loop, when you should (and shouldn't) use one, and how LangChain makes the code shorter. You finish with the Sweet Crumbs assistant rebuilt in LangChain, and a test file that checks it.

2 hours · 1 session · Trainer 70% · Students 30% · Runs in Google Colab · Case study: Sweet Crumbs Home Bakery

## Today at a glance

Topics 1–5 are ideas: what an agent is and how it works. Topics 6–8 are code: LangChain and testing. From today, students do **30%** of the session themselves.

1. [**01**Chatbot vs agentTalking vs doing · 10 min](#t1)
2. [**02**The four parts of an agentBrain, instructions, tools, memory · 10 min](#t2)
3. [**03**The agent loopThink → act → observe → repeat · 15 min](#t3)
4. [**04**Three levels of AITraditional, generative, agentic · 10 min](#t4)
5. [**05**Agent or not?Pick the simplest thing that works · 10 min](#t5)
6. [**06**Why LangChainOne adapter for every model · 10 min](#t6)
7. [**07**LangChain basicsModels, templates, chains · 20 min](#t7)
8. [**08**Testing your assistanttests.csv and pass rate · 15 min](#t8)

> **Where we are in the case study**
>
> Level 1 gave Sweet Crumbs a chatbot that knows the menu and remembers the customer. Today we learn what it still lacks to become an **agent**, rebuild it with LangChain, and write its first tests. Tomorrow (Day 4) it gets **tools** and starts acting by itself.

## 01 ·Chatbot vs agent

A chatbot answers with words. An agent is given a goal and takes actions until the goal is done.

Ask a chatbot "Cancel my order" and it tells you *how* to cancel. Ask an agent and it *cancels it*: it looks up the order, calls the cancel system, checks it worked and then tells you. The difference is not a smarter model; it's that the agent is **allowed to use tools** and **decides the steps itself**.

*[Interactive widget in the HTML version: Same request, chatbot vs agent]*

> **Real world**
>
> Many food-delivery and banking apps started with chatbots that only explained policies. Newer assistants can actually check your order status, start a refund or block a card, because they are connected to the company's systems. That connection is what makes them agents.

> **Analogy**
>
> A **receptionist** tells you which counter books train tickets. A **personal assistant** books the ticket, checks the PNR and sends it to you. Same knowledge; only one of them does the work.

*[Animated video in the HTML version: Watch: talking vs doing]*

> **Remember**
>
> - Chatbot = answers. Agent = goal + actions + checks.
> - What makes an agent: tools, and freedom to choose the steps.

#### Check yourself

**1. Which one is an agent?**

- A A bot that explains the refund policy in nice words
- **B A bot that looks up your order, starts the refund and confirms it ✓**
- C A bot that translates your message to Telugu
- D A bot that writes a poem about cakes

*Why:* Only B takes actions in other systems to reach a goal. A, C and D only produce text.

**2. What mainly turns a chatbot into an agent?**

- A A bigger model
- B A higher temperature
- C A longer system prompt
- **D Tools it can use, and freedom to decide the steps ✓**

*Why:* The same model becomes an agent when it can call tools and choose what to do next.

## 02 ·The four parts of an agent

Every agent has the same four parts: a brain, instructions, tools and memory.

| Part | What it is | At Sweet Crumbs | You learned it on |
| --- | --- | --- | --- |
| **Brain** | The LLM that reads and decides | `openai/gpt-oss-20b` on Groq | Day 1 |
| **Instructions** | The system prompt: role, facts, rules, format | "You are Sweet Crumbs' assistant…" | Day 2 |
| **Tools** | Python functions it is allowed to call | `get_price`, `is_open`, `log_order` | Day 4 (tomorrow) |
| **Memory** | What it keeps between steps and messages | The chat history; later, saved facts | Day 2, Day 5 |

*[Interactive widget in the HTML version: Build the bakery agent part by part]*

> **Real world**
>
> Coding assistants follow the same recipe: a model (brain), a set of rules for writing code (instructions), the ability to read files and run commands (tools), and the history of the task (memory). Different job, same four parts.

> **Analogy**
>
> A **new shop assistant**: a smart **brain**, the owner's **rulebook**, **hands** and a phone to actually do things, and a **notebook** to remember customers. Remove any one and the job suffers.

*[Animated video in the HTML version: Watch: assembling an agent]*

> **Remember**
>
> - Brain + instructions + tools + memory.
> - Without tools, it can only talk. Without instructions, it guesses. Without memory, it forgets.

#### Check yourself

**1. In an agent, what are "tools"?**

- A The API keys
- B The libraries you install with pip
- **C Functions the agent is allowed to call, like get\_price ✓**
- D The model's training data

*Why:* Tools are ordinary functions you give the agent so it can do things (look up, save, send).

**2. The bakery agent keeps forgetting which cake the customer asked for two messages ago. Which part is weak?**

- **A Memory ✓**
- B Tools
- C Brain
- D Format

*Why:* Remembering earlier messages is memory: the history must be sent with each call (Day 2).

## 03 ·The agent loop: think → act → observe → repeat

An agent works in a loop: decide the next step, do it, look at the result, and repeat until the goal is reached.

This pattern is often called **ReAct** (*Re*ason + *Act*). In each round the model either says "I need to use a tool" (act) or "I have the final answer" (stop). Your code runs the tool and hands the result back (observe). The loop ends when the model gives a final answer, or when you stop it after too many rounds.

*[Interactive widget in the HTML version: Watch the loop solve one customer question]*

> **Real world**
>
> **Google Maps** works in a loop too: plan a route, drive, see traffic, re-plan. An agent does the same with tools: try, look at the result, adjust. That's why an agent can handle questions nobody wrote exact steps for.

> **Analogy**
>
> **Cooking without a fixed recipe.** Decide (add salt), act (add it), taste (observe), decide again, until it tastes right. You don't plan every pinch in advance.

*[Animated video in the HTML version: Watch: one question, round the loop]*

> **Remember**
>
> - Think → act → observe → repeat, until a final answer.
> - The model decides; **your code** runs the tools. Always set a limit on rounds.

#### Check yourself

**1. In the agent loop, who actually runs the tool (for example, get\_price )?**

- A The model runs it on its own server
- **B Your code runs it, then sends the result back to the model ✓**
- C The customer runs it
- D Nobody; the model guesses the result

*Why:* The model only asks for a tool. Your program runs the function and returns the result. (Day 4 shows this in code.)

**2. When does the agent loop stop?**

- A After exactly one tool call
- B Never; it runs forever
- **C When the model gives a final answer, or when a round limit is reached ✓**
- D When the temperature reaches 0

*Why:* The model decides it's done, and you keep a safety limit so a confused agent can't loop forever.

## 04 ·Three levels of AI

Traditional software follows fixed rules. Generative AI creates content. Agentic AI uses that ability to take actions.

| Level | What it does | Who decides the steps | Bakery example |
| --- | --- | --- | --- |
| **Traditional software** | Follows rules a programmer wrote | The programmer, in advance | A bill calculator: price × quantity |
| **Generative AI** | Creates text, images or code when asked | The person asking, one request at a time | "Write a Diwali offer post" → a draft |
| **Agentic AI** | Plans and acts with tools to reach a goal | The model, step by step | Reads an order, checks the price, logs it, drafts a confirmation |

*[Interactive widget in the HTML version: Sort each example into its level]*

> **Real world**
>
> Most companies use all three side by side. The payment gateway is traditional software (it must be exact). Marketing uses generative AI for drafts. Support is moving to agents that can look things up and act, with a human approving anything risky.

> **Analogy**
>
> A **calculator** (always the same steps), a **friend who writes well** (gives you a draft when you ask), and an **intern** (you give a goal; they figure out the steps and report back).

*[Animated video in the HTML version: Watch: three levels of AI]*

> **Remember**
>
> - Traditional = fixed rules. Generative = creates. Agentic = creates *and* acts.
> - Higher level = more freedom, but also more cost and more risk.

#### Check yourself

**1. A GST calculator that always computes 18% of the bill is…**

- **A Traditional software ✓**
- B Generative AI
- C Agentic AI
- D A foundation model

*Why:* Fixed rule, same steps every time, written by a programmer: traditional software.

**2. What is the key difference between generative AI and agentic AI?**

- A Agentic AI uses a different kind of model
- B Generative AI can't write text
- **C Agentic AI decides steps and takes actions with tools; generative AI only produces content ✓**
- D There is no difference

*Why:* The same model can do both. Agentic means it is also allowed to plan and act.

## 05 ·Agent or not? Pick the simplest thing that works

Use an agent only when the steps can't be known in advance. If you can write the steps down, plain code is cheaper, faster and safer.

Agents are exciting, but every extra round of thinking costs time and tokens, and more freedom means more ways to go wrong. Engineers ask three questions, in order:

1. **Can I write the exact steps?** → write normal code (no AI).
2. **Do I just need text understood or written once?** → one LLM call (Level 1).
3. **Must it decide which steps to take, using tools?** → an agent.

*[Interactive widget in the HTML version: You decide: plain code, one LLM call, or an agent?]*

> **Real world**
>
> Teams that build reliable AI products often start with the simplest option and add agent freedom only where it clearly helps. At Sweet Crumbs, calculating a bill stays plain Python; writing a festival post is one LLM call; handling an unclear customer order is a job for the agent.

> **Analogy**
>
> You don't hire a **manager** to switch on a fan. Fixed jobs need a switch (code); creative one-off jobs need a writer (one LLM call); only open-ended jobs need someone who plans (an agent).

*[Animated video in the HTML version: Watch: choosing the simplest option]*

> **Remember**
>
> - Known steps → code. One-off text → one call. Unknown steps + tools → agent.
> - Simpler = cheaper, faster, easier to test.

#### Check yourself

**1. "Add 18% GST to every bill" should be built as…**

- **A Plain code ✓**
- B One LLM call
- C An agent
- D Three agents

*Why:* The steps are fixed and must be exact. Code never makes a maths mistake; an LLM might.

**2. Why not make everything an agent?**

- A Agents can't use Python
- B Agents only work in English
- C Agents don't need prompts
- **D They cost more, are slower and have more ways to go wrong ✓**

*Why:* Every round of thinking uses tokens and time, and freedom adds risk. Use agents where the freedom is worth it.

## 06 ·Why LangChain?

LangChain is a Python library that gives every model the same simple interface, plus ready-made pieces for prompts, tools, memory and agents.

On Day 1 you wrote the API call yourself with the `openai` library. That's fine for one call. But agents need tools, loops, memory and the ability to switch models, and writing all of that by hand is slow and easy to get wrong. LangChain provides these as tested building blocks, so you write less code.

```python
# Day 1: raw API call
from openai import OpenAI
client = OpenAI(api_key=KEY,
    base_url="https://api.groq.com/openai/v1")
r = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[{"role": "user",
               "content": "Eggless available?"}])
print(r.choices[0].message.content)
```

```python
# Day 3: the same call with LangChain
from langchain_groq import ChatGroq
llm = ChatGroq(model="openai/gpt-oss-20b")

reply = llm.invoke("Eggless available?")
print(reply.content)
```

*[Interactive widget in the HTML version: Switch the model provider: what changes in your code?]*

> **Real world**
>
> Model prices and quality change every few months. A team using LangChain can test a cheaper or better model by changing a line or two, instead of rewriting the app. On Day 10 we use this to give Sweet Crumbs a backup model when Groq is down.

> **Analogy**
>
> A **universal travel adapter**. Your laptop charger stays the same in every country; only the plug at the wall changes. LangChain is the adapter between your code and any model's "socket".

*[Animated video in the HTML version: Watch: one adapter, many models]*

> **Remember**
>
> - LangChain = one interface for many models + building blocks for agents.
> - Install with `pip install langchain langchain-groq`; the Groq piece reads `GROQ_API_KEY` from the environment.

#### Check yourself

**1. What is the main benefit of using LangChain for agents?**

- A It makes the model smarter
- **B Ready-made building blocks and one interface for many models ✓**
- C It removes the need for an API key
- D It trains the model on your data

*Why:* LangChain doesn't change the model; it saves you from writing the plumbing (prompts, tools, loops, memory) yourself.

**2. You switch Sweet Crumbs from Groq to OpenAI in LangChain. What mostly changes?**

- A The whole program
- B The prompts and the tests
- **C The import, the model line and the API key ✓**
- D Nothing at all, not even the key

*Why:* Like changing the wall plug: a different chat-model class, model name and key. The rest of your code stays the same.

## 07 ·LangChain basics: model, template, chain

Three pieces you'll use every day: a **chat model** you call with `invoke`, a **prompt template** with blanks to fill, and a **chain** that joins steps with the `|` pipe.

### ① The chat model

```python
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.3)
reply = llm.invoke([
    ("system", "You are Sweet Crumbs' assistant. Answer in under 30 words."),
    ("human",  "Do you make eggless cakes?"),
])
print(reply.content)     # the text, like response.choices[0].message.content on Day 1
```

Messages can be simple `(role, text)` pairs. LangChain calls the user **"human"** and the model **"ai"**; they mean the same as user and assistant.

### ② The prompt template

```python
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are the assistant for {business}. Answer in under 30 words."),
    ("human",  "{question}"),
])
```

Words in `{curly braces}` are blanks, filled when you run it. One template can serve the bakery, a tuition centre or a salon.

### ③ The chain

```python
from langchain_core.output_parsers import StrOutputParser

chain = prompt | llm | StrOutputParser()     # fill blanks → ask model → keep just the text
answer = chain.invoke({"business": "Sweet Crumbs Home Bakery",
                       "question": "Do you make eggless cakes?"})
print(answer)
```

The `|` pipe passes the output of one step into the next, like a conveyor belt. `StrOutputParser` takes the reply object and keeps just the text.

*[Interactive widget in the HTML version: Fill the template, follow the chain]*

> **Common trap**
>
> Because `{ }` means "blank" in a template, a system message containing real curly braces (for example JSON) causes an error about a missing variable. Write the menu as plain text lines, or double the braces `{{ }}`.

> **Real world**
>
> Mail merge in Word or a bulk WhatsApp greeting ("Dear {name}, happy Diwali!") works the same way as a template: one message, many fills. Chains are how bigger apps join steps: fill the prompt, ask the model, clean the answer, save it.

> **Analogy**
>
> A **printed form** with blanks (the template) moving along a **factory conveyor belt** (the chain): one station fills the blanks, the next asks the model, the last one wraps up the text.

*[Animated video in the HTML version: Watch: a chain is a conveyor belt]*

> **Remember**
>
> - `llm.invoke(messages)` → reply; text is in `.content`.
> - Template = blanks in `{ }`. Chain = `prompt | llm | parser`, run with `.invoke({...})`.

#### Check yourself

**1. In chain = prompt | llm | StrOutputParser() , what does the | do?**

- A Means "or": use whichever works
- B Runs the three steps at the same time
- C Divides the output
- **D Passes the output of each step into the next step ✓**

*Why:* It's a pipe: filled prompt → model → parser, like a conveyor belt.

**2. Your template is "You work for {business}. Answer {question}" . What must you pass to chain.invoke ?**

- **A A dict with keys "business" and "question" ✓**
- B Just the question as a string
- C The API key
- D Nothing; it fills itself

*Why:* Every blank needs a value: {"business": "...", "question": "..."} . A missing key raises an error.

## 08 ·Testing your assistant: tests.csv

Write down real customer questions and what a correct answer must contain. Run them all after every change.

Changing one line of a prompt can fix one answer and quietly break another. So we keep a small **test file**: each row is a question and a word or phrase the answer must include. A loop runs every question and prints PASS or FAIL. The **pass rate** tells you, in one number, whether a change made things better or worse.

```python
%%writefile tests.csv
question,must_include
How much is a plum cake?,500
Do you make eggless cakes?,eggless
Can I get a cake today evening?,24 hours
Do you deliver to Kakinada?,check with the owner
What is the price of 6 cupcakes?,480
```

*[Interactive widget in the HTML version: Run the tests, fix the prompt, run again]*

> **Real world**
>
> Software teams run automatic tests before every release. AI teams do the same with sets of example questions, often called **evals**. On Day 11 (capstone) your system must pass 20 real customer messages; that test set starts growing today.

> **Analogy**
>
> A **practice test with an answer key** before the real exam. You don't wait for the exam (real customers) to find out what you got wrong.

*[Animated video in the HTML version: Watch: test, fix, test again]*

> **Remember**
>
> - Each row: a real question + what the answer must contain.
> - Re-run all tests after every prompt change; watch the pass rate.

#### Check yourself

**1. Why run all the tests again after changing one line of the prompt?**

- A To use up free tokens
- B Because the API requires it
- **C A fix for one answer can quietly break another ✓**
- D Tests only work when run together

*Why:* Prompts affect every answer. Re-running everything catches new breaks early. This is called regression testing.

**2. Which is the best test row for Sweet Crumbs?**

- A "Hello" → must include "hello"
- **B "Can I get a cake today evening?" → must include "24 hours" ✓**
- C "Tell me a joke" → must include "joke"
- D "What is AI?" → must include "AI"

*Why:* B is a real customer question that checks a business rule. Good tests check the things that would cost the owner money if wrong.

## Today's build: the Sweet Crumbs assistant in LangChain

Run these cells in order in a new Colab notebook. Your Groq key must be in Colab Secrets as `GROQ_API_KEY` (Day 1).

### Cell 1 · Setup

```python
!pip install -q langchain langchain-groq

import os
from google.colab import userdata
os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")   # LangChain reads it from here

from langchain_groq import ChatGroq
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.3)
```

### Cell 2 · The assistant: template + memory + chain

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

SYSTEM = """ROLE:   You are the friendly assistant for Sweet Crumbs Home Bakery.
FACTS:  Plum cake Rs 500. Chocolate cake Rs 650. Cupcake Rs 80 each.
        Orders need 24 hours' notice. All cakes have eggless versions.
RULES:  Never promise a delivery time or place. If it isn't in FACTS,
        say "I'll check with the owner." Work out totals carefully.
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    MessagesPlaceholder("history"),          # the chat so far goes here
    ("human", "{question}"),
])
chain = prompt | llm | StrOutputParser()

history = []
def ask(question: str) -> str:
    answer = chain.invoke({"history": history, "question": question})
    history.extend([("human", question), ("ai", answer)])
    return answer

print(ask("Hi, I'm Ravi. Do you make eggless cakes?"))
print(ask("What's my name?"))
```

### Cell 3 · Tests

```python
import csv

def run_tests(path: str = "tests.csv") -> None:
    rows = list(csv.DictReader(open(path)))
    passed = 0
    for row in rows:
        answer = chain.invoke({"history": [], "question": row["question"]})
        ok = row["must_include"].lower() in answer.lower()
        passed += ok
        print("PASS" if ok else "FAIL", "|", row["question"], "→", answer[:70])
    print(f"\n{passed}/{len(rows)} passed ({passed / len(rows):.0%})")

run_tests()      # create tests.csv first with the %%writefile cell from topic 8
```

### Cell 4 · Sneak peek: the same assistant as a LangChain agent

```python
from langchain.agents import create_agent

agent = create_agent(model=llm, tools=[], system_prompt=SYSTEM)   # tools come tomorrow
result = agent.invoke({"messages": [{"role": "user", "content": "Do you make eggless cakes?"}]})
print(result["messages"][-1].content)
```

With an empty tool list it behaves like the chain above. On Day 4 we pass real tools like `get_price`, and the agent loop from topic 3 starts working by itself.

> **Test it like a customer**
>
> Ask about eggless options, a same-day cake, delivery to your town and the price of 6 cupcakes. Then run the tests. A good first prompt should pass at least 4 of 5.

### Your 30%: do it yourself

1. **Your business:** rewrite SYSTEM for the business you chose and change the `{business}` details.
2. **Your tests:** turn your 10 customer questions into `tests.csv` with a `must_include` for each. Run them and write down the pass rate.
3. **Improve:** change one thing in the prompt, run the tests again, and note whether the pass rate went up or down.
4. **Switch:** change `temperature` to 1.0 and run the tests twice. Do the results change between runs?
5. **Agent or not:** list three jobs in your business and label each: plain code, one LLM call, or agent.

> **Before Day 4**
>
> Write two Python functions your business would need, for example a price lookup and an "is it available?" check, with type hints and docstrings (Day 2). Tomorrow they become the agent's tools.

## Summary: Day 3 in one table

| Idea | One line | Analogy |
| --- | --- | --- |
| Chatbot vs agent | Answers vs acts to reach a goal | Receptionist vs personal assistant |
| Four parts | Brain, instructions, tools, memory | A new shop assistant |
| Agent loop | Think → act → observe → repeat | Cooking and tasting |
| Three levels | Fixed rules → creates → creates and acts | Calculator, writer, intern |
| Agent or not | Use the simplest option that works | Don't hire a manager to switch on a fan |
| LangChain | One interface for many models + building blocks | Universal travel adapter |
| Template and chain | Blanks in `{ }`; `prompt | llm | parser` | Form on a conveyor belt |
| Tests | Real questions + must-include; re-run every change | Practice test with answer key |

Ai Agents Workshop · Level 2 · Day 3 tutorial, prepared 18 November 2026. LangChain code follows the LangChain documentation as of November 2026 (`langchain-groq`, `create_agent`); libraries change quickly, so check versions before class. Bot answers in the simulators are typical examples, not live model output.
