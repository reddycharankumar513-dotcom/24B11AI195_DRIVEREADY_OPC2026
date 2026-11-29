Ai Agents Workshop · Level 2 Single agent · Day 4 (session 2 of 3)

# Tools, structured output and Google Sheets

Yesterday the assistant could only talk. Today it gets **hands**: Python functions it can call by itself to check prices and opening hours, and to save orders. You also learn to turn a messy chat into a clean, checked record, and to write it into a real Google Sheet.

2 hours · 1 session · Trainer 70% · Students 30% · Runs in Google Colab · Case study: Sweet Crumbs Home Bakery

## Today at a glance

Topics 1–5 are about **tools**: what they are, how the model uses them, and what can go wrong. Topics 6–8 are about **saving clean data**: Pydantic, Google Sheets and a `log_order` tool that ties it all together.

1. [**01**Why agents need toolsLive facts and real actions · 10 min](#t1)
2. [**02**How function calling worksThe model asks, your code runs · 15 min](#t2)
3. [**03**Writing good tools@tool, names, docstrings · 15 min](#t3)
4. [**04**The agent with toolscreate\_agent and the trace · 15 min](#t4)
5. [**05**Rate limits and tool errors429, retries, polite failures · 10 min](#t5)
6. [**06**Structured output with PydanticA form with checks · 15 min](#t6)
7. [**07**Saving to Google Sheetsgspread in Colab · 10 min](#t7)
8. [**08**Putting it togetherChat → order → sheet row · 10 min](#t8)

> **Where we are in the case study**
>
> Day 3: the Sweet Crumbs assistant could answer from the facts in its prompt. Today it can **look up** prices and hours with tools and **save** orders into the owner's Orders sheet. That covers the first half of the owner's wish list: no more copying orders from chat into a notebook.

## 01 ·Why agents need tools

A model only knows what it learned and what is in the prompt. Tools let it fetch live facts and take real actions.

An LLM can't check today's stock, can't read your database, can't do reliable maths on big numbers and can't save anything. It only produces text. A **tool** is a normal Python function you allow it to use. The model decides *when* a tool is needed; your function does the actual work, exactly and safely.

*[Interactive widget in the HTML version: Model alone, or does it need a tool?]*

> **Real world**
>
> When an assistant tells you the live status of your train or your parcel, it isn't remembering it; it called a tool that asked the railway or courier system. For Sweet Crumbs, prices can change and orders must be saved, so both need tools.

> **Analogy**
>
> A **smart student in an exam hall** can explain anything from memory, but can't tell you today's gold price or update the class register. Give them a **phone and the register** (tools) and they can.

*[Animated video in the HTML version: Watch: from guessing to knowing]*

> **Remember**
>
> - Tools = fresh facts (prices, hours, stock) + actions (save, send) + exact work (maths).
> - The model chooses; the tool does the work.

#### Check yourself

**1. Which question needs a tool?**

- A "Write a birthday wish for my mother"
- B "What is a plum cake?"
- **C "How many cupcakes are left in stock today?" ✓**
- D "Translate 'thank you' into Telugu"

*Why:* Today's stock is live data the model can't know. The others are text the model can write itself.

**2. Why use a get\_price tool instead of putting prices in the prompt?**

- **A Prices can change and the maths must be exact; the tool reads the current menu and calculates ✓**
- B Prompts can't contain numbers
- C Tools are free and prompts are not
- D The model can't read prices

*Why:* A tool always uses the latest menu and Python's exact arithmetic. Both matter when money is involved.

## 02 ·How function calling works

The model never runs your code. It replies with a request, "call get\_price with these arguments", and your program runs it and sends the result back.

Along with the messages, you send a short **description of each tool**: its name, what it does, and its inputs. When the model needs one, its reply contains a **tool call** instead of text. Your code runs the function, adds the result to the messages as a **tool** message, and calls the model again. This is the agent loop from Day 3, made real.

*[Interactive widget in the HTML version: Watch the messages list during one tool call]*

> **Real world**
>
> All major model providers support this same pattern (often called **function calling** or **tool use**). It's how assistants book meetings, search the web or query a database: the model writes the request, the company's own code carries it out.

> **Analogy**
>
> A **waiter and the kitchen**. The waiter (model) doesn't cook. He writes an order ticket ("2 dosa, less oil"), the kitchen (your code) cooks it, and the waiter brings the dish back and talks to the customer.

*[Animated video in the HTML version: Watch: the waiter and the kitchen]*

> **Remember**
>
> - You send tool descriptions; the model replies with a tool call; your code runs it; the result goes back as a `tool` message.
> - The model can ask for a tool, but only your code can run it, so you stay in control.

#### Check yourself

**1. When the model decides it needs get\_price , what does it send back?**

- A The price, which it calculated itself
- **B A tool call: the tool's name and the arguments, like item="plum cake", qty=3 ✓**
- C The Python code of get\_price
- D Nothing; the tool runs automatically on the server

*Why:* The model only writes the request. Your program reads it and runs the function.

**2. After your code runs the tool, how does the model learn the result?**

- A It reads your Python variables directly
- B It guesses
- C The result is printed on screen and the model sees it
- **D The result is added to the messages as a tool message, and the model is called again ✓**

*Why:* The model only knows what's in the messages. The tool result goes in as a new message.

## 03 ·Writing good tools with `@tool`

In LangChain, `@tool` turns a normal function into a tool. The name, type hints and docstring become the description the model reads.

```python
from langchain.tools import tool

MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a quantity of one menu item.

    Args:
        item: Menu item, e.g. "plum cake", "chocolate cake" or "cupcake"
        qty: How many the customer wants
    """
    price = MENU.get(item.lower().strip())
    if price is None:
        return f"'{item}' is not on the menu. We have: {', '.join(MENU)}."
    return f"{qty} x {item} = Rs {price * qty}"
```

| Rule | Why |
| --- | --- |
| **snake\_case name** that says what it does (`get_price`, not `tool1`) | The name is the first thing the model reads |
| **Type hints** on every input | LangChain needs them to build the input description |
| **Docstring**: when to use it, plus one example per input | This is how the model picks the right tool |
| **One job** per tool | Small tools are easier for the model to choose and for you to test |
| **Return a helpful message** on bad input, don't crash | The model can read it and ask the customer again |

*[Interactive widget in the HTML version: Does the docstring change which tool the model picks?]*

> **Real world**
>
> When an agent calls the wrong tool, the fix is very often the tool's **name and docstring**, not the model. Teams treat tool descriptions like a user manual written for the model.

> **Analogy**
>
> **Labels on kitchen drawers.** A new helper finds the spoons fast if the drawer says "spoons". If every drawer says "stuff", they'll open the wrong one, however smart they are.

*[Animated video in the HTML version: Watch: labels on the drawers]*

> **Remember**
>
> - `@tool` + clear snake\_case name + type hints + a docstring that says when to use it.
> - On bad input, return a helpful message instead of raising an error.

#### Check yourself

**1. The agent keeps calling is\_open when customers ask about prices. What should you fix first?**

- A Use a bigger model
- B Raise the temperature
- **C The tool names and docstrings, so each says clearly when to use it ✓**
- D Remove all tools

*Why:* The model chooses tools by reading their names and descriptions. Vague labels cause wrong picks.

**2. A customer asks for a "donut", which isn't on the menu. What should get\_price do?**

- A Raise a KeyError and stop the agent
- **B Return a message like "'donut' is not on the menu. We have: …" ✓**
- C Return 0
- D Make up a price

*Why:* A clear message lets the model explain politely and suggest real items. Returning 0 would quote a wrong price.

## 04 ·The agent with tools: `create_agent`

Give `create_agent` a model, a list of tools and a system prompt. It runs the whole think → act → observe loop for you.

```python
from langchain.agents import create_agent

agent = create_agent(model=llm, tools=[get_price, is_open], system_prompt=SYSTEM)

result = agent.invoke({"messages": [{"role": "user",
          "content": "Are you open on Sunday? And how much for 2 chocolate cakes?"}]})

for m in result["messages"]:      # the trace: every step the agent took
    m.pretty_print()
print(result["messages"][-1].content)   # the final answer
```

The result holds every message from the run: the question, each tool call, each tool result, and the final answer. Reading this **trace** is how you see what the agent actually did, and how you debug it.

*[Interactive widget in the HTML version: Read the trace: how many tools does each question need?]*

> **Real world**
>
> Developers spend a lot of their time reading agent traces, just like reading a call log in customer support. When an answer is wrong, the trace shows whether the model picked the wrong tool, passed wrong arguments, or misread a correct result.

> **Analogy**
>
> A **delivery tracking timeline**: picked up → in transit → out for delivery → delivered. The trace is the agent's tracking timeline for one question.

*[Animated video in the HTML version: Watch: reading the trace]*

> **Remember**
>
> - `create_agent(model, tools, system_prompt)` → `.invoke({"messages": [...]})`.
> - The final answer is the last message; the full list is the trace. Every model call costs tokens.

#### Check yourself

**1. Where is the agent's final answer in result ?**

- **A result["messages"][-1].content ✓**
- B result["messages"][0].content
- C result.choices[0].message.content
- D result["tools"]

*Why:* The last message is the final answer. The first one is the customer's question. (Option C is the Day 1 raw API style.)

**2. "Open Sunday? Price of 2 chocolate cakes?" needs two tools. Roughly how many times is the model called?**

- A Once
- B Exactly two times
- **C At least two: once to ask for tools, then again to write the answer from the results ✓**
- D Zero; tools answer directly

*Why:* The model asks for tools in one call (it can ask for both at once), then is called again with the results. More tools can mean more rounds, and more tokens.

## 05 ·Rate limits and tool errors

Free API keys allow only a certain number of requests and tokens per minute. Agents make several calls per question, so they hit these limits faster.

When you go over the limit, the API answers with error **429 (Too Many Requests)**. LangChain's chat models retry a couple of times automatically (`max_retries`), but a busy agent can still run out. Three habits keep you safe:

1. **Own key per student.** Limits are per account; twenty students on one key share one limit.
2. **Fewer, smaller calls.** Short prompts, trimmed history, test with a few questions, not a hundred.
3. **Catch errors and reply politely** (Day 2): `try/except` around the agent call; tools return messages instead of crashing.

```python
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)   # retry 429s a few times

try:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    answer = result["messages"][-1].content
except Exception as e:                   # last line of defence for the customer
    print("Agent error:", e)             # you see the real problem…
    answer = "Sorry, I'm a little busy. Please try again in a minute."   # …the customer sees this
```

*[Interactive widget in the HTML version: Hit the limit on purpose]*

> **Real world**
>
> Railway booking sites face a similar rush at Tatkal time: too many requests at once and some are told to wait. APIs do the same to stay fair for everyone. Paid plans raise the limit; good design avoids hitting it.

> **Analogy**
>
> A **toll plaza** that lets a fixed number of vehicles through each minute. Extra cars wait. If your whole class drives through one booth (one shared key), everyone waits.

*[Animated video in the HTML version: Watch: the toll plaza]*

> **Remember**
>
> - 429 = slow down. `max_retries` handles short bursts.
> - Own key per student, small tests, try/except around the agent.

#### Check yourself

**1. What does error 429 mean?**

- A Your API key is wrong
- B The model name is wrong
- C The tool has a bug
- **D Too many requests in a short time; wait and try again ✓**

*Why:* 429 is a rate limit. A wrong key is 401; a wrong model name is 404.

**2. Twenty students share one Groq key and keep getting 429. Best fix?**

- **A Each student uses their own free key ✓**
- B Raise the temperature
- C Add more tools
- D Send longer prompts

*Why:* Limits are per account. Separate keys give each student their own limit.

## 06 ·Structured output with Pydantic

Describe the record you want as a Pydantic class. The model fills it in, and Pydantic checks every field before your code uses it.

On Day 2 you asked for JSON in the prompt and hoped for the best. **Pydantic** is a Python library that defines a record's fields and their types, and **rejects** data that doesn't fit. LangChain's `with_structured_output` makes the model reply in exactly that shape.

```python
from typing import Literal
from pydantic import BaseModel, Field

class Order(BaseModel):
    """A cake order taken from a customer's chat message."""
    name: str = Field(description="Customer's first name")
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(description="Menu item")
    qty: int = Field(description="How many", ge=1)          # ge=1: at least 1
    date: str = Field(description="Pickup date as the customer said it, e.g. '24 Dec'")
    eggless: bool = Field(description="True if the customer asked for eggless")

extractor = llm.with_structured_output(Order)
order = extractor.invoke("hi ravi here, need 2 plum cakes for 24th dec, eggless pls")
print(order)            # name='Ravi' item='plum cake' qty=2 date='24 Dec' eggless=True
print(order.qty * 500)  # 1000, a real int, ready for maths
```

*[Interactive widget in the HTML version: Pydantic checks every field]*

> **Real world**
>
> Online forms such as IRCTC or college admission portals won't let you submit an age of "abc" or a date in the wrong format. Pydantic is that form check for data coming out of a model, before it reaches your sheet, your bill or your database.

> **Analogy**
>
> A **bank deposit slip checked at the counter**. The cashier won't accept it if the amount box says "some money" or the account number is missing. Clean slips only.

*[Animated video in the HTML version: Watch: a form that checks itself]*

> **Remember**
>
> - A Pydantic class = field names + types + descriptions + rules (`Literal`, `ge=1`).
> - `llm.with_structured_output(Order)` returns a checked `Order`, not a string.

#### Check yourself

**1. What does Pydantic add on top of "please reply in JSON"?**

- A It makes the model faster
- **B It defines exact fields and types and rejects data that doesn't fit ✓**
- C It saves the data to Google Sheets
- D It translates the message

*Why:* Pydantic is a checker: wrong types, missing fields or values outside the rules are caught before your code uses them.

**2. With item: Literal["plum cake", "chocolate cake", "cupcake"] , what happens if the data says item = "donut"?**

- A It is saved as "donut"
- B It is changed to "plum cake"
- **C Pydantic raises a validation error ✓**
- D The field is left empty

*Why:* Literal allows only the listed values. Anything else is rejected.

## 07 ·Saving to Google Sheets

A Google Sheet is the simplest database a small business already understands. In Colab, three lines connect to it.

```python
from google.colab import auth
auth.authenticate_user()                 # a pop-up asks you to sign in with Google

import gspread
from google.auth import default
creds, _ = default()
gc = gspread.authorize(creds)            # gc = your Google Sheets client

sh = gc.create("Sweet Crumbs Orders")    # first time only; later: gc.open("Sweet Crumbs Orders")
ws = sh.sheet1                           # the first tab
ws.append_row(["name", "item", "qty", "date", "eggless", "total"])   # header row
ws.append_row(["Ravi", "plum cake", 2, "24 Dec", "yes", 1000])      # one order
```

`append_row` adds one row at the bottom. Each order becomes one row, and the owner sees it instantly on her phone in the Google Sheets app. (In Week 2, in VS Code, we'll use a service-account key file instead of this Colab sign-in.)

*[Interactive widget in the HTML version: Append orders to the sheet]*

> **Real world**
>
> Lots of small shops, tuition centres and event planners already run on Google Sheets: orders, attendance, payments. An agent that writes into the sheet they already use is easier to adopt than a new app they have to learn.

> **Analogy**
>
> The shop's **order register**, but one that fills itself in, never has messy handwriting, and can be checked from home.

*[Animated video in the HTML version: Watch: one order, one row]*

> **Remember**
>
> - Colab: `auth.authenticate_user()` → `gspread.authorize(creds)` → `gc.open(...)` → `ws.append_row([...])`.
> - One order = one row; keep the columns in the same order every time.

#### Check yourself

**1. Which gspread call adds a new order at the bottom of the sheet?**

- **A ws.append\_row([...]) ✓**
- B gc.create(...)
- C auth.authenticate\_user()
- D gspread.authorize(...)

*Why:* append\_row writes one row after the last filled one. create makes a new spreadsheet.

**2. Why save orders to Google Sheets instead of printing them in Colab?**

- A Printing uses more tokens
- B Colab can't print tables
- C Sheets make the model smarter
- **D The data stays after the notebook closes, and the owner can see it on her phone ✓**

*Why:* Printed output disappears with the session. A sheet is saved, shared and already familiar to the owner.

## 08 ·Putting it together: the `log_order` tool

Wrap "check the order, work out the total, save the row" in one tool. The agent decides when an order is complete and calls it.

```python
@tool
def log_order(name: str, item: str, qty: int, date: str, eggless: bool) -> str:
    """Save a confirmed cake order to the Orders sheet.
    Use only when the customer has given their name, item, quantity and pickup date."""
    try:
        order = Order(name=name, item=item, qty=qty, date=date, eggless=eggless)   # Pydantic check
    except Exception as e:
        return f"Could not save the order: {e}. Ask the customer to correct it."
    total = MENU[order.item] * order.qty
    ws.append_row([order.name, order.item, order.qty, order.date,
                   "yes" if order.eggless else "no", total])
    return f"Saved: {order.qty} x {order.item} for {order.name} on {order.date}, Rs {total}."
```

Notice what the docstring says: *use only when* all details are known. If the customer forgets the date, the agent should ask, not save half an order. The tool also double-checks with Pydantic, so even if the agent makes a mistake, a bad row never reaches the sheet.

*[Interactive widget in the HTML version: One message, all the way to the sheet]*

> **Real world**
>
> This is the core of most business agents: understand a messy request, check it, act on it, confirm it. For now the agent saves straight away; on **Day 7** we add an owner-approval step before anything is saved or sent.

> **Analogy**
>
> A **careful billing clerk**: listens to the customer, fills the order form, checks every box, writes it in the register and reads it back. The `log_order` tool is the form, the check and the register in one.

*[Animated video in the HTML version: Watch: chat to sheet, end to end]*

> **Remember**
>
> - Good tools check their own inputs (Pydantic) and return clear messages.
> - The docstring says *when* to use the tool: here, only when the order is complete.

#### Check yourself

**1. The customer says "2 plum cakes please" but gives no name or date. What should a well-built agent do?**

- A Call log\_order with a blank name and date
- B Make up a name and today's date
- **C Ask for the name and pickup date, then call log\_order ✓**
- D Refuse the order

*Why:* The docstring says "use only when name, item, quantity and date are given". Missing details → ask first.

**2. Why does log\_order build an Order(...) inside it, when the agent already passed the values?**

- A To make the code longer
- **B A second check: if the agent passes bad values, Pydantic stops them before they reach the sheet ✓**
- C Google Sheets only accepts Pydantic objects
- D To call the model again

*Why:* Never fully trust model output that is about to be saved. Checking inside the tool protects the owner's data.

## Today's build: a Sweet Crumbs agent that looks up and saves

Run these cells in order in a new Colab notebook. Your Groq key must be in Colab Secrets as `GROQ_API_KEY`.

### Cell 1 · Setup

```python
!pip install -q langchain langchain-groq gspread

import os
from google.colab import userdata, auth
os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")

from langchain_groq import ChatGroq
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

auth.authenticate_user()
import gspread
from google.auth import default
creds, _ = default()
gc = gspread.authorize(creds)
sh = gc.create("Sweet Crumbs Orders")      # run once; next time use gc.open("Sweet Crumbs Orders")
ws = sh.sheet1
ws.append_row(["name", "item", "qty", "date", "eggless", "total"])
print("Sheet ready:", sh.url)
```

### Cell 2 · Data, the Order model and three tools

```python
from typing import Literal
from pydantic import BaseModel, Field
from langchain.tools import tool

MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
HOURS = {"monday": "9 am to 8 pm", "tuesday": "9 am to 8 pm", "wednesday": "9 am to 8 pm",
         "thursday": "9 am to 8 pm", "friday": "9 am to 8 pm", "saturday": "9 am to 8 pm",
         "sunday": "10 am to 6 pm"}

class Order(BaseModel):
    """A cake order taken from a customer's chat message."""
    name: str = Field(description="Customer's first name")
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(description="Menu item")
    qty: int = Field(description="How many", ge=1)
    date: str = Field(description="Pickup date as the customer said it")
    eggless: bool = Field(description="True if the customer asked for eggless")

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a quantity of one menu item.

    Args:
        item: Menu item, e.g. "plum cake", "chocolate cake" or "cupcake"
        qty: How many the customer wants
    """
    price = MENU.get(item.lower().strip())
    if price is None:
        return f"'{item}' is not on the menu. We have: {', '.join(MENU)}."
    return f"{qty} x {item} = Rs {price * qty}"

@tool
def is_open(day: str) -> str:
    """Check the bakery's opening hours for a day of the week, e.g. "sunday"."""
    hours = HOURS.get(day.lower().strip())
    return f"Open {hours} on {day}." if hours else f"'{day}' is not a day of the week."

@tool
def log_order(name: str, item: str, qty: int, date: str, eggless: bool) -> str:
    """Save a confirmed cake order to the Orders sheet.
    Use only when the customer has given their name, item, quantity and pickup date."""
    try:
        order = Order(name=name, item=item.lower().strip(), qty=qty, date=date, eggless=eggless)
    except Exception as e:
        return f"Could not save the order: {e}. Ask the customer to correct it."
    total = MENU[order.item] * order.qty
    ws.append_row([order.name, order.item, order.qty, order.date,
                   "yes" if order.eggless else "no", total])
    return f"Saved: {order.qty} x {order.item} for {order.name} on {order.date}, Rs {total}."
```

### Cell 3 · The agent

```python
from langchain.agents import create_agent

SYSTEM = """ROLE:   You are the friendly order assistant for Sweet Crumbs Home Bakery.
FACTS:  Orders need 24 hours' notice. All cakes have eggless versions.
RULES:  Always use get_price for prices and is_open for timings; never guess them.
        Before log_order, make sure you have name, item, quantity and pickup date; ask if missing.
        After saving, read the order back with the total.
FORMAT: Under 60 words, friendly, English or Telugu matching the customer."""

agent = create_agent(model=llm, tools=[get_price, is_open, log_order], system_prompt=SYSTEM)

history = []
def chat(text: str) -> str:
    global history
    try:
        result = agent.invoke({"messages": history + [{"role": "user", "content": text}]})
        history = result["messages"]                  # keep the whole run as memory
        return history[-1].content
    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."

print(chat("Are you open on Sunday? How much are 2 chocolate cakes?"))
print(chat("I'm Ravi. Please book 2 eggless chocolate cakes for 24 Dec."))   # check your sheet!
```

### Cell 4 · See what it did

```python
for m in history:
    m.pretty_print()        # question → tool calls → tool results → answers
```

> **Test it like a customer**
>
> Ask for a "donut" (not on the menu), order without giving a date, and order 0 cupcakes. In each case the agent should ask or explain, and nothing wrong should appear in the sheet. Then add these as new rows in your `tests.csv` from Day 3.

### Your 30%: do it yourself

1. **Your tools:** turn the two functions you wrote for homework into `@tool`s for your own business, with clear docstrings.
2. **Your record:** write a Pydantic class for one record in your business (an admission enquiry, a tailoring order, a booking) and test it with `with_structured_output` on 5 messy messages.
3. **Your sheet:** create a sheet for your business and a `log_…` tool that saves your record.
4. **Break it:** rename one tool to `tool1` with docstring "does stuff". Does the agent still pick it correctly? Change it back.
5. **Read the trace:** for one question, count the tool calls and model calls with `pretty_print()`.

> **Before Day 5**
>
> Write 15–20 facts about your business (policies, timings, delivery areas, FAQs) in a text file. Tomorrow the agent learns to search them (RAG) instead of carrying them all in the prompt.

## Summary: Day 4 in one table

| Idea | One line | Analogy |
| --- | --- | --- |
| Tools | Functions for live facts, actions and exact work | Phone and register for the exam student |
| Function calling | Model asks, your code runs, result goes back as a message | Waiter and kitchen |
| Good tools | snake\_case name, type hints, docstring with "when to use" | Labelled kitchen drawers |
| create\_agent | Model + tools + prompt; the trace shows every step | Delivery tracking timeline |
| Rate limits | 429 = slow down; own key, small tests, try/except | Toll plaza |
| Pydantic | Fields + types + rules; rejects bad data | Deposit slip checked at the counter |
| Google Sheets | `append_row` = one order, one row | A register that fills itself |
| log\_order | Check → total → save → confirm, only when complete | Careful billing clerk |

Ai Agents Workshop · Level 2 · Day 4 tutorial, prepared 18 November 2026. LangChain code follows the LangChain documentation as of November 2026 (`@tool` from `langchain.tools`, `create_agent`, `with_structured_output`); gspread in Colab follows the gspread documentation. Libraries change quickly, so run the build once before class. Agent traces and replies in the simulators are typical examples, not live output; the rate limit in the demo is an example number, not Groq's actual limit.
