Ai Agents Workshop · Level 3 Multi-agent · Day 6 (session 1 of 3)

# Workflows, planning and LangGraph

Level 3 begins. Before several agents can work as a team, we need a way to **draw and control the path** a message takes: which step runs first, who decides what happens next, and where it ends. Today you learn how agents plan, build a router in plain Python, and then rebuild it as a **LangGraph** workflow you can see as a picture.

2 hours · 1 session · Trainer 50% · Students 50% · Runs in Google Colab · Case study: Sweet Crumbs Home Bakery

## Today at a glance

Topics 1–3 are ideas: when to fix the steps, how agents plan, and a router written with plain `if/else`. Topics 4–8 rebuild that router in LangGraph. From today, students do **half** of each session: draw your own workflow first, then build it.

1. [**01**Workflows vs agentsFixed path or free choice · 10 min](#t1)
2. [**02**Planning techniquesChain-of-Thought, ReAct, Plan-and-Execute · 15 min](#t2)
3. [**03**A router in plain PythonClassify, then if/else · 10 min](#t3)
4. [**04**LangGraph stateThe file that travels · 10 min](#t4)
5. [**05**Nodes and edgesSteps and arrows · 15 min](#t5)
6. [**06**Conditional edgesDecisions in the graph · 15 min](#t6)
7. [**07**Seeing the graph runDraw it, stream it · 10 min](#t7)
8. [**08**Agents inside a workflowThe Sweet Crumbs router · 15 min](#t8)

> **Where we are in the case study**
>
> After Day 5, one agent does everything. As the bakery grows, it's clearer to split the work: one path for **questions**, another for **orders**. Today we build that split as a workflow. On Day 7 the two paths become two agents with an owner-approval step between them, and on Day 8 we add a third agent and a supervisor.

## 01 ·Workflows vs agents

In a **workflow**, you decide the steps in advance. In an **agent**, the model decides the steps as it goes. Real systems mix both.

|  | Workflow | Agent |
| --- | --- | --- |
| Who decides the path? | You, in code | The model, at run time |
| Predictable? | Yes: same input, same steps | Less: it may take different steps |
| Good for | Known processes: order → check → save → confirm | Open questions: "help me plan a party order" |
| Sweet Crumbs | Every message is first sorted: order, question or other | Inside each path, the agent picks its tools |

The usual pattern is a **workflow on the outside, agents on the inside**: you fix the big steps (sort, handle, approve, save) and let agents handle the parts that need judgement.

*[Interactive widget in the HTML version: Workflow, agent, or both?]*

> **Real world**
>
> A bank's loan process is a workflow: application → document check → credit check → approval → disbursal, always in that order. Inside "document check", an AI agent might read the documents and flag problems, but it can't skip the approval step.

> **Analogy**
>
> A **train** follows fixed tracks and stations (workflow). An **auto-rickshaw** picks its own route through traffic (agent). For a long journey you often use both: the train between cities, an auto inside the city.

*[Animated video in the HTML version: Watch: the train and the auto-rickshaw]*

> **Remember**
>
> - Workflow = you fix the path. Agent = the model chooses the path.
> - Best of both: fixed big steps, agents for the judgement inside them.

#### Check yourself

**1. "Every order must be checked, approved by the owner, then saved." Workflow or agent?**

- A Agent: let the model decide whether to ask the owner
- **B Workflow: the steps are known and must always happen in that order ✓**
- C Neither
- D Only one LLM call

*Why:* A rule that must never be skipped (owner approval) belongs in the fixed path, not in the model's choices.

**2. What is the common way to combine workflows and agents?**

- A Never combine them
- B Agent outside, workflow inside
- C Use only agents for everything
- **D Workflow for the big fixed steps, agents for the parts that need judgement ✓**

*Why:* Fixed where it must be predictable, flexible where it needs judgement.

## 02 ·Planning techniques: how an agent thinks through a task

Three common ways to make a model plan: think step by step, think-and-act in a loop, or write the whole plan first and then carry it out.

| Technique | How it works | Good for |
| --- | --- | --- |
| **Chain-of-Thought (CoT)** | Ask the model to reason step by step before answering | Maths and logic in one reply, no tools |
| **ReAct** (Day 3) | Think → act with a tool → observe → repeat | Questions where each step depends on the last result |
| **Plan-and-Execute** | First write a numbered plan, then do each step, then check | Bigger tasks with several parts, like a party order |

*[Interactive widget in the HTML version: One big request, three ways to plan]*

> **Real world**
>
> Many research and coding assistants first show a plan ("1. search… 2. compare… 3. write…") and then carry it out step by step. Writing the plan first makes long tasks easier to check, and lets a human correct the plan before any work is done.

> **Analogy**
>
> **CoT** is showing your working in a maths exam. **ReAct** is cooking by tasting as you go. **Plan-and-Execute** is a wedding planner's checklist: write every task first, then tick them off one by one.

*[Animated video in the HTML version: Watch: three ways to plan]*

> **Remember**
>
> - CoT = think step by step in one reply. ReAct = think + tools in a loop. Plan-and-Execute = plan first, then do.
> - Bigger, multi-part tasks benefit from a written plan.

#### Check yourself

**1. Which technique writes a full numbered plan before doing any step?**

- A Chain-of-Thought
- B ReAct
- **C Plan-and-Execute ✓**
- D Few-shot

*Why:* Plan-and-Execute separates planning from doing. ReAct decides one step at a time.

**2. The agent from Day 4 that calls get\_price, reads the result, then decides the next step is using…**

- **A ReAct ✓**
- B Plan-and-Execute
- C No planning at all
- D Chain-of-Thought only

*Why:* Think → act → observe → repeat is ReAct, the loop inside create\_agent .

## 03 ·A router in plain Python first

Before LangGraph, write the workflow with what you already know: one LLM call to sort the message, then `if/else` to send it down the right path.

```python
from typing import Literal
from pydantic import BaseModel, Field

class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description="order = wants to buy or book; faq = asks about prices, timings or policies; other = anything else")

classifier = llm.with_structured_output(Intent)        # Day 4: structured output

def handle(message: str) -> str:
    intent = classifier.invoke(message).intent        # 1. sort
    if intent == "order":                             # 2. route
        return take_order(message)
    elif intent == "faq":
        return answer_faq(message)
    else:
        return "I can help with cakes, orders and our policies. What would you like?"
```

This is already a workflow: the path is fixed in code, and the model only makes one decision (the intent). It works, so why learn LangGraph? Because real workflows grow: you'll want to **see** the path as a picture, **pass data** between many steps, **pause** for the owner's approval (Day 7) and **loop** between several agents (Day 8). Plain if/else gets messy fast; LangGraph keeps it organised.

*[Interactive widget in the HTML version: Run messages through the plain-Python router]*

> **Real world**
>
> Call centres have used this idea for years: "Press 1 for orders, 2 for questions". An LLM router does the same, but understands the customer's own words, so nobody has to press anything.

> **Analogy**
>
> The **reception desk at a hospital**: one person listens to each patient and sends them to the right department. The receptionist doesn't treat anyone; they only route.

*[Animated video in the HTML version: Watch: the reception desk]*

> **Remember**
>
> - Router = classify once (structured output) + if/else.
> - The model makes one small decision; your code controls the path.

#### Check yourself

**1. In the plain-Python router, what does the LLM decide?**

- A The whole path, step by step
- **B Only the intent: order, faq or other ✓**
- C Nothing; it's all keywords
- D Which Python version to use

*Why:* One small, structured decision; the if/else does the rest. That's what makes it a workflow.

**2. Why use Literal["order", "faq", "other"] for the intent?**

- A It makes the model faster
- B It translates the message
- **C The answer can only be one of the three words your if/else expects ✓**
- D It's required by Python

*Why:* Remember Day 2's few-shot lesson: code needs answers in a fixed shape. Literal guarantees it.

## 04 ·LangGraph state: the file that travels

In LangGraph, every step reads from and writes to one shared dictionary called the **state**.

```python
from typing_extensions import TypedDict

class BakeryState(TypedDict):
    message: str     # what the customer wrote
    intent: str      # filled in by the classify step
    reply: str       # filled in by whichever path handles it
```

A `TypedDict` lists the keys and their types, like a form with named boxes. Each step (called a **node**) receives the current state and returns **only the keys it changes**. LangGraph merges that update into the state and passes it on.

*[Interactive widget in the HTML version: Watch the state fill up as it moves through the steps]*

> **Real world**
>
> In a hospital, the **patient file** goes from reception to the doctor to the lab to the pharmacy. Each department adds its own section and passes it on. Nobody rewrites the whole file.

> **Analogy**
>
> A **job card in a car service centre**: the advisor writes the complaint, the mechanic adds the work done, the cashier adds the bill. One card, filled in step by step.

*[Animated video in the HTML version: Watch: one job card, filled step by step]*

> **Remember**
>
> - State = one shared dict, defined with `TypedDict`.
> - Each node returns only the keys it changes, e.g. `return {"intent": "faq"}`.

#### Check yourself

**1. The classify node decides the intent is "faq". What should it return?**

- A The whole state, rewritten
- B The string "faq"
- C Nothing; it prints the intent
- **D {"intent": "faq"} : only the key it changes ✓**

*Why:* Nodes return partial updates as a dict; LangGraph merges them into the state.

**2. Why does every step share one state instead of passing separate variables?**

- **A Any later step can read what earlier steps wrote, like one file passed between departments ✓**
- B Python can't pass variables
- C It uses fewer tokens
- D The model requires it

*Why:* One shared record keeps all the information in one place as it moves through the graph.

## 05 ·Nodes and edges: the steps and the arrows

A **node** is a step (a Python function). An **edge** is an arrow saying which step comes next. `START` and `END` mark where the graph begins and stops.

```python
from langgraph.graph import StateGraph, START, END

def classify(state: BakeryState) -> dict:
    return {"intent": classifier.invoke(state["message"]).intent}

def answer_faq(state: BakeryState) -> dict:
    return {"reply": "…answer from search_faq…"}

builder = StateGraph(BakeryState)          # 1. a new graph that uses our state
builder.add_node("classify", classify)     # 2. add the steps
builder.add_node("faq", answer_faq)
builder.add_edge(START, "classify")        # 3. connect them
builder.add_edge("classify", "faq")
builder.add_edge("faq", END)
graph = builder.compile()                  # 4. compile before running

result = graph.invoke({"message": "Do you deliver?"})
print(result["reply"])
```

*[Interactive widget in the HTML version: Build the graph line by line]*

> **Real world**
>
> Flowcharts on factory floors, Swiggy's order timeline and a college admission process are all graphs: boxes for steps, arrows for "what next". LangGraph lets you write that flowchart as code that actually runs.

> **Analogy**
>
> A **metro map**: stations are nodes, the lines between them are edges. START is where you get on; END is where you get off.

*[Animated video in the HTML version: Watch: a metro map of steps]*

> **Remember**
>
> - `StateGraph(State)` → `add_node` → `add_edge` → `compile()` → `invoke({...})`.
> - Every node needs a path from START and a path to END.

#### Check yourself

**1. In LangGraph, what is a node?**

- A An arrow between two steps
- B The model's API key
- **C A step: a Python function that reads the state and returns updates ✓**
- D The final answer

*Why:* Nodes are steps (functions); edges are the arrows that connect them.

**2. You add the nodes but forget builder.add\_edge(START, "classify") . What happens?**

- A It works; LangGraph guesses the first step
- **B The graph has no entry point, so LangGraph raises an error ✓**
- C It runs every node at once
- D The model picks a random node

*Why:* The graph must know where to start. Without an edge from START, it has no entry point.

## 06 ·Conditional edges: decisions inside the graph

A conditional edge runs a small function to choose the next node. That's how the graph sends an order one way and a question another way.

```python
def route(state: BakeryState) -> str:
    return state["intent"]                 # "order", "faq" or "other"

builder.add_conditional_edges(
    "classify",                            # after this node…
    route,                                 # …call this function…
    {"order": "order", "faq": "faq", "other": "other"},   # …and go to the matching node
)
```

The routing function reads the state and returns a label. The dictionary maps each label to the next node's name. This is the `if/else` from topic 3, written as an arrow that splits three ways.

*[Interactive widget in the HTML version: Send a message through the router graph]*

> **Real world**
>
> Railway points switch a train onto one of several tracks. The train doesn't decide; the signal box does, based on the schedule. A conditional edge is that switch: it reads the state and sets the track.

> **Analogy**
>
> A **road junction with a traffic police officer**: one road in, three roads out. The officer looks at each vehicle (the state) and waves it down the right road.

*[Animated video in the HTML version: Watch: one road in, three roads out]*

> **Remember**
>
> - `add_conditional_edges(from_node, route_fn, {label: node})`.
> - The route function only reads the state and returns a label; it doesn't do the work.

#### Check yourself

**1. What does the routing function return?**

- **A A label, such as "faq", that picks the next node ✓**
- B The customer's reply
- C A new state
- D The model name

*Why:* It's a switch: read the state, return a label. The mapping turns the label into a node name.

**2. Your classifier returns "complaint", but the mapping only has order, faq and other. What should you do?**

- A Nothing; LangGraph will guess
- B Raise the temperature
- C Delete the conditional edge
- **D Keep the Literal and mapping in sync: add "complaint" to both, with its own node ✓**

*Why:* Every label the classifier can return needs a matching entry in the mapping. Literal keeps the list fixed.

## 07 ·Seeing the graph run: draw it, stream it

Two habits make graphs easy to trust: draw the graph as a picture, and stream each step as it runs.

```python
from IPython.display import Image, display
display(Image(graph.get_graph().draw_mermaid_png()))     # the picture, inside Colab

for step in graph.stream({"message": "Do you deliver?"}, stream_mode="updates"):
    print(step)       # {'classify': {'intent': 'faq'}} then {'faq': {'reply': '...'}}
```

The picture shows whether the arrows go where you meant. Streaming shows **which node ran and what it changed**, one step at a time. If a question goes down the wrong path, the first streamed line (the intent) tells you why.

*[Interactive widget in the HTML version: invoke() vs stream(): what you see]*

> **Real world**
>
> A **courier tracking page** shows every scan: picked up, reached hub, out for delivery. When a parcel goes to the wrong city, you can see exactly which hub sent it there. Streaming gives you that view of your graph.

> **Analogy**
>
> Watching a **cricket replay ball by ball** instead of only seeing the final score. The final score (invoke) tells you what happened; ball by ball (stream) tells you how.

*[Animated video in the HTML version: Watch: final score vs ball by ball]*

> **Remember**
>
> - `graph.get_graph().draw_mermaid_png()` → picture. `graph.stream(..., stream_mode="updates")` → one line per node.
> - Debug wrong answers by finding the first step that went wrong.

#### Check yourself

**1. "Do you deliver?" got an order-taking reply. What's the quickest way to find out why?**

- A Rewrite the whole graph
- **B Stream it and check what the classify step returned as the intent ✓**
- C Use a bigger model
- D Delete the faq node

*Why:* The first streamed update shows the intent. If it says "order", the classifier is the problem.

**2. What does draw\_mermaid\_png() give you?**

- A A photo of the bakery
- B The model's reasoning
- **C A picture of the graph's nodes and arrows ✓**
- D The test results

*Why:* It draws the structure you built, so you can check every arrow before running anything.

## 08 ·Agents inside a workflow: the Sweet Crumbs router

Put a small agent inside each path. The workflow decides *which* agent handles the message; the agent decides *how*.

```python
faq_agent = create_agent(model=llm, tools=[search_faq, get_price, is_open],
                         system_prompt=FAQ_PROMPT)      # answers questions only
order_agent = create_agent(model=llm, tools=[get_price, log_order],
                           system_prompt=ORDER_PROMPT)  # takes orders only

def answer_faq(state: BakeryState) -> dict:
    result = faq_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    return {"reply": result["messages"][-1].content}
```

Each agent now has **fewer tools and a shorter, focused prompt**. Fewer choices mean fewer wrong tool picks, and you can test and improve each path on its own. This is the first step towards a team of agents.

*[Interactive widget in the HTML version: Three messages through the full router]*

> **Real world**
>
> A restaurant has a host who seats you, a waiter who takes your order and a cashier who bills you. Each has a small, clear job and only the tools they need. That's easier to train and check than one person doing everything.

> **Analogy**
>
> **Departments in a college office**: the front desk sends you to Admissions or Exams. Each department knows its own rules well and doesn't need to know the others'.

*[Animated video in the HTML version: Watch: focused agents inside the workflow]*

> **Remember**
>
> - Workflow outside (classify → route), focused agents inside (faq, order).
> - Fewer tools per agent → better choices, easier testing.

#### Check yourself

**1. Why give the faq agent only search\_faq, get\_price and is\_open, and not log\_order?**

- A LangGraph allows only three tools
- B To make the graph picture smaller
- **C It only answers questions; without log\_order it can't accidentally save an order ✓**
- D log\_order is broken

*Why:* Give each agent only the tools its job needs. Fewer choices = fewer mistakes, and some mistakes become impossible.

**2. In this design, what decides that a message is an order?**

- **A The classify node and the conditional edge ✓**
- B The order agent itself
- C The customer presses a button
- D Google Sheets

*Why:* The workflow routes; the agent then handles the message it was given.

## Today's build: the Sweet Crumbs router in LangGraph

Start from your Day 5 notebook (setup, `llm`, the tools and the FAQ collection). Add these cells after it.

### Cell 1 · State and classifier

```python
!pip install -q langgraph
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END

class BakeryState(TypedDict):
    message: str
    intent: str
    reply: str

class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description="order = wants to buy or book cakes; faq = asks about prices, timings or "
                    "policies; other = greetings or anything unrelated to the bakery")

classifier = llm.with_structured_output(Intent)
```

### Cell 2 · Two focused agents

```python
FAQ_PROMPT = """You answer questions for Sweet Crumbs Home Bakery.
Use get_price for prices, is_open for timings and search_faq for policies. Never guess.
If the answer isn't found, say "I'll check with the owner." Under 50 words."""

ORDER_PROMPT = """You take cake orders for Sweet Crumbs Home Bakery.
Use get_price for totals. Before log_order, make sure you have name, item, quantity and
pickup date; ask for anything missing. After saving, read the order back. Under 60 words."""

faq_agent = create_agent(model=llm, tools=[search_faq, get_price, is_open], system_prompt=FAQ_PROMPT)
order_agent = create_agent(model=llm, tools=[get_price, log_order], system_prompt=ORDER_PROMPT)
```

### Cell 3 · Nodes, edges, compile

```python
def classify(state: BakeryState) -> dict:
    return {"intent": classifier.invoke(state["message"]).intent}

def ask_agent(agent, message: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": message}]})
    return result["messages"][-1].content

def answer_faq(state: BakeryState) -> dict:
    return {"reply": ask_agent(faq_agent, state["message"])}

def take_order(state: BakeryState) -> dict:
    return {"reply": ask_agent(order_agent, state["message"])}

def other(state: BakeryState) -> dict:
    return {"reply": "Hello from Sweet Crumbs! I can help with cakes, prices, orders and our policies."}

def route(state: BakeryState) -> str:
    return state["intent"]

builder = StateGraph(BakeryState)
builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, {"order": "order", "faq": "faq", "other": "other"})
builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)
graph = builder.compile()

from IPython.display import Image, display
display(Image(graph.get_graph().draw_mermaid_png()))
```

### Cell 4 · Run and watch

```python
tests = ["Do you deliver to my area?",
         "I'm Ravi, book 2 eggless plum cakes for 24 Dec",
         "Good morning!",
         "Is the plum cake nut-free?"]

for msg in tests:
    print("\nCustomer:", msg)
    for step in graph.stream({"message": msg}, stream_mode="updates"):
        print("  ", step)
```

> **Test it like a customer**
>
> Try messages that are hard to sort: "I want to know if you can make 2 cakes by tomorrow" (question or order?), "hi" and a Telugu-English mix. Check the intent in the stream. If one is routed wrongly, improve the `Field(description=...)` or add a few-shot example (Day 2).

> **Note**
>
> This graph has no conversation memory yet: each message is handled on its own. On Day 7 we add a checkpointer to the graph, so it remembers each customer and can pause for the owner's approval.

### Your 50%: do it yourself

1. **Draw first:** on paper, draw the workflow you sketched for homework. Mark every decision as a diamond.
2. **Your state:** write a `TypedDict` with the keys your workflow needs.
3. **Your router:** build a classifier with `Literal` intents for your business and a graph with at least 3 nodes and 1 conditional edge.
4. **See it:** draw the graph in Colab and compare it with your paper drawing. Fix any arrow that's different.
5. **Test every path:** send at least one real message down each branch and save the streamed output in your notebook.

> **Before Day 7**
>
> Day 7 is the first offline lab day, in VS Code. Install Python and VS Code on your laptop (or check the lab PC), and make sure you can open your GitHub repository there. Also list the steps in your business where the owner must say yes before anything happens.

## Summary: Day 6 in one table

| Idea | One line | Analogy |
| --- | --- | --- |
| Workflow vs agent | You fix the path vs the model chooses it | Train vs auto-rickshaw |
| Planning | CoT, ReAct, Plan-and-Execute | Show working, taste as you cook, wedding checklist |
| Plain router | Classify once, then if/else | Hospital reception |
| State | One shared dict; nodes return only what they change | Job card at a service centre |
| Nodes and edges | Steps and arrows, START to END, then compile | Metro map |
| Conditional edges | A function picks the next node | Traffic police at a junction |
| Draw and stream | Picture of the graph; one update per step | Ball-by-ball replay |
| Agents in a workflow | Workflow routes, focused agents handle | College office departments |

Ai Agents Workshop · Level 3 · Day 6 tutorial, prepared 19 November 2026. LangGraph code follows the LangGraph Graph API documentation as of November 2026 (`StateGraph`, `START`, `END`, `add_conditional_edges`); run the build once before class. `draw_mermaid_png()` uses an online drawing service by default, so it needs internet. Agent replies, plans and streamed outputs in the simulators are typical examples, not live output.
