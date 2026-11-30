Ai Agents Workshop · Level 1 Fundamentals · Day 2 of 2

# Prompts, memory and the Python agents need

Day 1 gave you one API call. Today you learn to control what the model says (prompts), to make it remember (history), and the five pieces of Python that every agent in this workshop is built from. By the end, Sweet Crumbs has a chatbot that knows its menu, remembers the customer and never crashes.

2 hours · 1 session · Trainer 90% · Students 10% · Runs in Google Colab · Case study: Sweet Crumbs Home Bakery

## Today at a glance

Topics 1–5 are about **talking to the model well**. Topics 6–9 are the **Python** you'll use every day from Day 3 onwards. Every topic ends with two questions; your score is kept in the side panel.

1. [**01**Messages and rolessystem, user, assistant · 10 min](#t1)
2. [**02**The system promptRole · Facts · Rules · Format · 15 min](#t2)
3. [**03**Few-shot examplesShow, don't just tell · 10 min](#t3)
4. [**04**Asking for JSONAnswers your code can use · 15 min](#t4)
5. [**05**Memory by handThe chat loop + trimming · 15 min](#t5)
6. [**06**Dicts and JSON in PythonThe bakery menu as data · 10 min](#t6)
7. [**07**Functions and type hintsThe shape of every tool · 10 min](#t7)
8. [**08**DecoratorsWhat the @ really does · 10 min](#t8)
9. [**09**try / exceptFail politely, never crash · 10 min](#t9)

> **Where we are in the case study**
>
> Day 1: Sweet Crumbs' bot could answer *one* question. Today it becomes a real chatbot: it follows the owner's rules, remembers who it is talking to, turns orders into data and handles errors politely. On Day 3 it becomes an **agent**, and on Day 4 it gets tools.

## 01 ·Messages and roles

Every call sends a list of messages. Each message has a role: system, user or assistant.

The `messages` list is the whole conversation the model sees, top to bottom. **system** = your instructions to the model (the customer never sees them). **user** = what the person typed. **assistant** = what the model replied earlier. The model reads the whole list and writes the next assistant message.

The list is a script. The model's job is always the same: write the next assistant line.

> **Real world**
>
> ChatGPT's "custom instructions" and a company's support-bot settings are both just a **system** message added above your chat. The owner of Sweet Crumbs will never type in the chat, but her rules live in the system message of every call.

> **Analogy**
>
> A **drama script**. The *system* message is the director's note at the top ("you are a polite shopkeeper"). *User* and *assistant* are the two actors' lines. The model is handed the script and asked to write the next line.

*[Animated video in the HTML version: Watch: a conversation is a script]*

> **Remember**
>
> - system = instructions · user = the person · assistant = the model's earlier replies.
> - The model always writes the *next* assistant message.

#### Check yourself

**1. Where should the bakery owner's rules ("never promise a delivery time") go?**

- **A In the system message ✓**
- B In every user message the customer types
- C In an assistant message
- D In the model name

*Why:* The system message carries your instructions on every call; customers never see or need to type them.

**2. What does the assistant role hold in the messages list?**

- A The developer's instructions
- B The API key
- **C The model's earlier replies in the conversation ✓**
- D The customer's questions

*Why:* assistant messages are what the model said before. Sending them back is how the conversation continues.

## 02 ·The system prompt: Role · Facts · Rules · Format

A good system prompt is a job description in four parts. Leave one out and you can predict exactly what goes wrong.

| Part | What it says | Sweet Crumbs example | Missing it causes… |
| --- | --- | --- | --- |
| **Role** | Who the model is, and for whom | You are the assistant for Sweet Crumbs Home Bakery. | Generic, robotic answers |
| **Facts** | What it must know | Orders need 24 hours' notice. All cakes come eggless. Plum cake Rs 500. | Made-up prices and policies |
| **Rules** | What it must and must never do | Never promise a delivery time. If unsure, say "I'll check with the owner." | Risky promises |
| **Format** | How the answer should look | Under 50 words, friendly, match the customer's language. | Long, rambling replies |

*[Interactive widget in the HTML version: Prompt builder: switch parts off and watch the answer change]*

> **Real world**
>
> Call-centre staff work from a **script and a policy sheet**: who you are, what we offer, what you must never say, how to greet. A system prompt is that sheet for the model. Companies keep their system prompts as carefully as their code.

> **Analogy**
>
> A new employee's **first-day briefing**. Tell them who they work for, hand them the price list, explain the rules, show how to talk to customers. Skip any part and you'll see the mistake on day one.

*[Animated video in the HTML version: Watch: briefing a new employee]*

> **Remember**
>
> - Role → identity. Facts → no guessing. Rules → no risky promises. Format → right length and tone.
> - When a reply is wrong, ask: which of the four parts was missing or unclear?

#### Check yourself

**1. The bot quotes "Rs 800–1,200" for a plum cake that actually costs Rs 500. Which part of the prompt is missing?**

- A Role
- **B Facts ✓**
- C Format
- D Temperature

*Why:* Without the price in Facts, the model guesses something plausible. Give it the real number.

**2. The bot promises "delivery in 30 minutes" even though it knows the menu and prices. What should you add?**

- A More facts about cakes
- B A higher temperature
- C A longer Role description
- **D A rule: "Never promise a delivery time; say you'll check with the owner" ✓**

*Why:* Knowing the facts isn't the same as knowing the limits. Rules say what it must never do.

## 03 ·Few-shot examples: show, don't just tell

Put two or three worked examples in the messages and the model copies their pattern, format included.

Instructions alone ("classify this message") leave room for interpretation: one reply says "This looks like an order", another says "Category: Order". Your code can't use answers that change shape. **Few-shot prompting** adds example question–answer pairs as earlier user/assistant turns, so the model sees exactly what a correct answer looks like.

```python
messages = [
    {"role": "system", "content": "Label the customer message with one word: order, question or complaint."},
    # three examples = "few shots"
    {"role": "user", "content": "need 2 plum cakes for friday"},     {"role": "assistant", "content": "order"},
    {"role": "user", "content": "do you have eggless?"},             {"role": "assistant", "content": "question"},
    {"role": "user", "content": "the cake was dry yesterday"},       {"role": "assistant", "content": "complaint"},
    # the real message
    {"role": "user", "content": new_message},
]
```

*[Interactive widget in the HTML version: Zero-shot vs few-shot: can your code use the answer?]*

> **Real world**
>
> Support teams auto-label incoming emails as "refund", "delivery" or "technical" so they reach the right person. A handful of labelled examples in the prompt is often enough to make those labels consistent. Sweet Crumbs will use exactly this to route messages to the right agent on Day 6.

> **Analogy**
>
> Training a **new cashier**: you don't explain billing for an hour, you show two finished bills. By the third customer, they write bills in exactly the same layout.

*[Animated video in the HTML version: Watch: learning from three examples]*

> **Remember**
>
> - Zero-shot = instructions only. Few-shot = instructions + 2–5 examples.
> - Examples fix the *format*, which is what your code depends on.

#### Check yourself

**1. What is "few-shot" prompting?**

- A Calling the API only a few times
- B Training the model on a small dataset
- **C Including a few example inputs and correct outputs in the prompt ✓**
- D Using a smaller model

*Why:* Few-shot = examples inside the prompt. Nothing is trained; the model copies the pattern for this call.

**2. Your classifier sometimes replies "Order", sometimes "This is an order request." Best fix?**

- **A Add a few example messages with one-word answers ✓**
- B Raise the temperature
- C Remove the system message
- D Send the message twice

*Why:* Examples show the exact shape of a correct answer. Keep temperature low too.

## 04 ·Asking for JSON: answers your code can use

People read sentences; programs read fields. Ask the model to reply in JSON, then turn it into a Python dict with `json.loads`.

To save an order to a sheet, your code needs `name`, `item`, `qty`, `date` as separate fields, not a paragraph. **JSON** (JavaScript Object Notation) is the standard text format for that: keys in double quotes, values as text, numbers, `true`/`false`, lists or nested objects.

```python
import json

SYSTEM = """Extract the order from the customer's message.
Return ONLY JSON, no other text, with these keys:
name (text), item (text), qty (number), date (text), eggless (true/false)."""

reply = response.choices[0].message.content     # a string that looks like JSON
order = json.loads(reply)                        # string → Python dict
print(order["item"], order["qty"])               # plum cake 2
```

*[Interactive widget in the HTML version: Messy message → JSON → Python dict]*

> **Real world**
>
> A **Google Form** versus a **WhatsApp message**. The form gives the owner clean columns; the chat gives her a story to retype. From Day 4 onwards, every agent turns chat into form-like JSON so it can save, calculate and send.

> **Analogy**
>
> A **letter** versus an **application form**. Both carry the same information, but only the form has labelled boxes a clerk (your code) can process without reading the whole thing.

*[Animated video in the HTML version: Watch: from a chat message to clean fields]*

> **Remember**
>
> - Name every key and its type in the prompt; say "Return ONLY JSON".
> - `json.loads` turns the text into a dict. Wrap it in `try/except`: models sometimes add extra text.

#### Check yourself

**1. What does json.loads(reply) do?**

- A Sends the reply to the model again
- **B Converts a JSON-formatted string into a Python dict ✓**
- C Saves the reply to a file
- D Checks whether the order is correct

*Why:* loads = load from a string. The result is a dict you can index: order["qty"] .

**2. json.loads fails with JSONDecodeError . The reply starts with "Sure! Here is the JSON:". What's the best fix?**

- A Raise the temperature
- B Remove the keys from the prompt
- C Use a bigger context window
- **D Say "Return ONLY JSON, no other text", and catch the error with try/except ✓**

*Why:* Extra words break parsing. Tighten the instruction, keep temperature low, and handle failures gracefully.

## 05 ·Memory by hand: the chat loop

To make a chatbot remember, keep a list of messages and append every question and every reply to it.

Day 1 showed that the model is stateless. Now you write the receptionist: a `history` list that starts with the system message, grows by two messages per turn, and is sent in full every time. Because history grows forever, real apps **trim** it: keep the system message plus the last few turns.

The loop every chatbot runs. The model never changes; the list does.

```python
history = [{"role": "system", "content": SYSTEM}]
MAX_TURNS = 6                                     # keep the last 6 messages

def chat(user_text: str) -> str:
    history.append({"role": "user", "content": user_text})
    recent = [history[0]] + history[1:][-MAX_TURNS:] # system + last few
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b", messages=recent, temperature=0.3)
    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    return reply
```

*[Interactive widget in the HTML version: Chat loop simulator: what does the model actually receive?]*

> **Real world**
>
> Long support chats get slower and costlier because every message carries the whole history. That's why apps summarise or drop old turns. For Sweet Crumbs, the last few turns are enough to remember the customer's name and order.

> **Analogy**
>
> A **class notebook** you read aloud from the first page every time you ask the teacher a question. Useful, but after 50 pages you start reading only the last few, and anything on the torn-out pages is forgotten.

*[Animated video in the HTML version: Watch: the chat loop, and what trimming forgets]*

> **Remember**
>
> - Start with the system message; append user, call, append assistant, repeat.
> - Trim old turns to control cost, but anything trimmed is forgotten.

#### Check yourself

**1. After 3 full turns (3 questions and 3 replies), how many messages are in history , counting the system message?**

- A 3
- **B 7 ✓**
- C 6
- D 4

*Why:* 1 system + 3 user + 3 assistant = 7. It grows by two every turn.

**2. You keep only the last 2 messages to save tokens. The customer gave their name 5 turns ago. What happens?**

- A The model still remembers it from training
- B The API stores it for you
- **C The bot forgets the name, because it isn't in the messages sent ✓**
- D The call fails

*Why:* The model only knows what is in this call's messages. Trimming saves tokens but drops old facts; keep important facts (like the name) another way.

## 06 ·Python for agents ①: dicts and JSON

A dict stores data as key → value pairs. It is how agents hold menus, orders and messages.

```python
MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}   # key → value

MENU["plum cake"]                  # 500
MENU.get("donut", "not on menu")   # 'not on menu'  (no crash)
MENU["donut"]                      # KeyError: 'donut'  (crash!)

order = {"name": "Ravi", "item": "plum cake", "qty": 2, "eggless": True}
order["qty"] * MENU[order["item"]] # 1000

import json
text = json.dumps(order)           # dict → JSON string, to send or save
back = json.loads(text)            # JSON string → dict
```

You've already used dicts: every message is one (`{"role": ..., "content": ...}`) and `messages` is a **list of dicts**. JSON looks almost the same but is **text**: double quotes only, `true`/`false`/`null` instead of `True`/`False`/`None`.

*[Interactive widget in the HTML version: Look it up in the menu]*

> **Real world**
>
> Every API you'll touch in this workshop speaks JSON: the request you send to Groq, the reply it returns, Telegram messages, Google Sheets rows. In Python they all become dicts and lists.

> **Analogy**
>
> Your **phone contacts**: look up a name (key) to get a number (value). Search for a name that isn't saved and you get nothing; `.get()` is the polite "contact not found" instead of the phone crashing.

*[Animated video in the HTML version: Watch: looking things up in a dict]*

> **Remember**
>
> - `d[key]` crashes if the key is missing; `d.get(key, default)` doesn't.
> - Keys are exact: "Plum Cake" ≠ "plum cake". Normalise with `.lower().strip()`.
> - `dumps` = dict → text; `loads` = text → dict.

#### Check yourself

**1. MENU = {"cupcake": 80} . What does MENU.get("donut", 0) return?**

- **A 0 ✓**
- B KeyError
- C None
- D 80

*Why:* .get returns the default you gave (0) when the key is missing, without crashing.

**2. Which is valid JSON?**

- A {'item': 'cupcake', 'eggless': True}
- B {item: "cupcake", eggless: true}
- **C {"item": "cupcake", "eggless": true} ✓**
- D {"item": "cupcake", "eggless": True}

*Why:* JSON needs double-quoted keys and strings, and lowercase true . Option A is a Python dict, not JSON.

## 07 ·Python for agents ②: functions, type hints and docstrings

A function is a named machine: inputs in, output out. Type hints and a docstring say what goes in and what comes out.

```python
def get_price(item: str, qty: int = 1) -> int:
    """Return the total price in rupees for qty of an item on the Sweet Crumbs menu."""
    return MENU[item.lower().strip()] * qty

get_price("cupcake", 6)    # 480
get_price("Plum Cake")     # 500  (qty defaults to 1)
```

| Piece | Meaning |
| --- | --- |
| `item: str`, `qty: int = 1` | Parameters with **type hints** and a default value |
| `-> int` | What it returns |
| `"""Return the total…"""` | The **docstring**: one line saying what the function does |

> **Why agents care**
>
> On Day 4 you'll turn functions like this into **tools** the model can call. The model never sees your code; it decides when and how to call a tool by reading its **name, type hints and docstring**. A vague docstring means the model calls the wrong tool.

*[Interactive widget in the HTML version: Call get\_price, and see why type hints are only labels]*

> **Real world**
>
> A UPI app has one function to check a balance and another to send money; each takes clear inputs and returns one result. Sweet Crumbs' agents will have `get_price`, `is_open`, `log_order`: small, well-named functions with one job each.

> **Analogy**
>
> A **vending machine**. The slots are labelled (coins here, choice there) and it gives back one item. Type hints are those labels; the docstring is the sticker explaining what the machine sells.

*[Animated video in the HTML version: Watch: a function is a labelled machine]*

> **Remember**
>
> - One job per function, a clear name, type hints, a one-line docstring.
> - Python does not enforce type hints; they are for readers, tools and models.

#### Check yourself

**1. In def get\_price(item: str, qty: int = 1) -> int: , what does -> int mean?**

- A qty must be an integer
- B The function runs once
- C The function converts the result to an int automatically
- **D It's a hint that the function returns an integer ✓**

*Why:* -> int is the return-type hint. It documents; it doesn't convert or enforce.

**2. Why will docstrings matter when functions become agent tools?**

- A They make the function run faster
- **B The model reads them to decide when and how to call the tool ✓**
- C Python refuses to run functions without them
- D They hide the code from the model

*Why:* The model sees the tool's name, parameters and description, not your code. A clear docstring is how it picks the right tool.

## 08 ·Python for agents ③: decorators, the @ sign

A decorator wraps a function to add extra behaviour, such as logging, without changing the function's code.

```python
import functools

def log_call(func):                              # takes a function…
    @functools.wraps(func)                       # (keeps the name and docstring)
    def wrapper(*args, **kwargs):
        print(f"→ calling {func.__name__}{args}")
        result = func(*args, **kwargs)           # run the original
        print(f"← {func.__name__} returned {result!r}")
        return result
    return wrapper                               # …returns a wrapped one

@log_call                                        # same as: get_price = log_call(get_price)
def get_price(item: str, qty: int = 1) -> int:
    """Return the total price in rupees for qty of an item on the menu."""
    return MENU[item.lower().strip()] * qty
```

*[Interactive widget in the HTML version: Same function, with and without the wrapper]*

> **Real world**
>
> You'll meet decorators everywhere: `@tool` in LangChain turns a function into an agent tool (Day 4), `@app.route("/")` in Flask turns a function into a web page. The @ line is always "wrap this function with extra powers".

> **Analogy**
>
> **Gift wrapping.** The gift (your function) stays exactly the same; the wrapping adds something around it, like a card that says who it's from. Or a **security guard** at a gate who notes everyone going in and out without changing the office inside.

*[Animated video in the HTML version: Watch: wrapping a function]*

> **Remember**
>
> - `@deco` above `def f` means `f = deco(f)`.
> - The wrapper runs extra code before and after, then returns the original result.

#### Check yourself

**1. Writing @log\_call above def get\_price(...) is the same as…**

- A log\_call = get\_price(log\_call)
- B Calling log\_call() once at the start of the program
- **C get\_price = log\_call(get\_price) ✓**
- D Deleting get\_price

*Why:* The decorator receives the function and gives back a wrapped version under the same name.

**2. On Day 4 you'll write @tool above get\_price . What does that probably do?**

- **A Wraps the function so an agent can discover and call it as a tool ✓**
- B Rewrites the function's code
- C Runs the function immediately
- D Deletes the docstring

*Why:* Same idea as @log\_call : the function stays the same, the wrapper adds what the agent needs (name, description, schema).

## 09 ·Python for agents ④: try / except, failing politely

Things will go wrong: no internet, rate limits, bad JSON, unknown cakes. `try/except` catches the error and lets you reply politely instead of crashing.

```python
from openai import RateLimitError, AuthenticationError, APIConnectionError

try:
    response = client.chat.completions.create(model=MODEL, messages=history)
    reply = response.choices[0].message.content
except RateLimitError:
    reply = "We're a little busy. Please try again in a minute."
except AuthenticationError:
    reply = "Setup problem: please tell the owner the API key isn't working."
except APIConnectionError:
    reply = "I can't reach the server right now. Please try again shortly."
print(reply)
```

*[Interactive widget in the HTML version: Make it fail on purpose]*

> **Real world**
>
> When a UPI payment fails, the app says "Payment failed, money not debited, try again"; it doesn't close itself. A bot that crashes leaves the customer with silence. On Day 10 we go further with retries and backup models; today we learn the basic net.

> **Analogy**
>
> A **safety net under a tightrope walker**. Most of the time it's never used. When there's a slip, the show doesn't end in disaster: the walker lands safely and the audience gets an explanation.

*[Animated video in the HTML version: Watch: the safety net]*

> **Remember**
>
> - Wrap anything that can fail: API calls, `json.loads`, dict lookups on user input.
> - Catch specific errors and give a useful message. Never `except: pass`, which hides problems.

#### Check yourself

**1. Without try/except, what happens when the API returns a 429 rate-limit error?**

- A Python retries automatically forever
- B The reply is an empty string
- C The model answers anyway
- **D The program stops with an error and the customer gets no reply ✓**

*Why:* An unhandled exception ends the program. (The OpenAI client does a couple of quick retries first, but if those fail, it raises.)

**2. Which is the worst way to handle errors in a customer-facing bot?**

- A except RateLimitError: with a "try again shortly" message
- **B except: pass ✓**
- C except json.JSONDecodeError: asking the model again
- D except KeyError: replying "that item isn't on our menu"

*Why:* except: pass swallows every error silently: the customer gets nothing and you never learn what broke.

## Today's build: a Sweet Crumbs chatbot that remembers

Everything from today in one Colab cell: the menu as a dict, a system prompt built from it, a priced function with a decorator, the chat loop with trimming, and try/except so it never crashes. Run the Day 1 setup cell (install, key, `client`) first.

```python
import json, functools
from openai import RateLimitError, APIConnectionError

MODEL = "openai/gpt-oss-20b"
MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}

SYSTEM = f"""ROLE:   You are the friendly assistant for Sweet Crumbs Home Bakery.
FACTS:  Menu with prices in rupees: {json.dumps(MENU)}
        Orders need 24 hours' notice. All cakes have eggless versions.
RULES:  Never promise a delivery time. If it isn't in FACTS, say "I'll check with the owner."
        Remember the customer's name and order during the chat.
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"   [log] {func.__name__}{args} -> {result!r}")
        return result
    return wrapper

@log_call
def get_price(item: str, qty: int = 1) -> int:
    """Return the total price in rupees for qty of an item on the menu."""
    return MENU[item.lower().strip()] * qty

history = [{"role": "system", "content": SYSTEM}]
MAX_TURNS = 8

def chat(user_text: str) -> str:
    history.append({"role": "user", "content": user_text})
    recent = [history[0]] + history[1:][-MAX_TURNS:]
    try:
        response = client.chat.completions.create(model=MODEL, messages=recent, temperature=0.3)
        reply = response.choices[0].message.content
    except RateLimitError:
        reply = "We're a little busy. Please try again in a minute."
    except APIConnectionError:
        reply = "I can't reach the server right now. Please try again shortly."
    history.append({"role": "assistant", "content": reply})
    return reply

print("Total for 6 cupcakes:", get_price("cupcake", 6))
while True:
    text = input("You: ")
    if text.lower().strip() in ("bye", "exit", "quit"):
        print("Bot: Thank you for visiting Sweet Crumbs!")
        break
    print("Bot:", chat(text))
```

> **Test it like a customer**
>
> Say your name, ask for an eggless chocolate cake for tomorrow, ask the price for two, then ask "what did I order?". It should remember the name and the order, quote Rs 1,300 and never promise a delivery time.

### Your 10%: try it different ways

1. **Prompt parts:** delete the RULES lines and ask "Can you deliver in 1 hour?". Put them back and ask again.
2. **Few-shot:** build a classifier for your business with three examples, and test it on five new messages.
3. **JSON:** ask the bot to return the order as JSON with name, item, qty, date and eggless, then `json.loads` it inside try/except.
4. **Memory:** set `MAX_TURNS = 2`, tell it your name, chat for three turns, then ask your name. Explain what happened.
5. **Your business:** rebuild this cell for your own business: its menu or catalogue as a dict, one function with a docstring, and its own SYSTEM prompt.

> **Before Level 2 (Day 3)**
>
> Bring your 10 customer questions and your business's catalogue as a Python dict. On Day 3 the chatbot becomes an **agent**: we meet the agent loop and LangChain, and on Day 4 your functions become tools it can call by itself.

## Summary: Day 2 in one table

| Idea | One line | Analogy |
| --- | --- | --- |
| Messages and roles | system = instructions, user = person, assistant = model's replies | A drama script |
| System prompt | Role · Facts · Rules · Format | First-day briefing |
| Few-shot | A few worked examples fix the format | Showing a cashier two bills |
| JSON output | Ask for fields, then `json.loads` | Application form, not a letter |
| Memory by hand | Append, send all, trim old turns | Reading the notebook aloud |
| Dicts and JSON | key → value; `.get` doesn't crash | Phone contacts |
| Functions | One job, type hints, docstring | Labelled vending machine |
| Decorators | `@d` means `f = d(f)` | Gift wrapping |
| try / except | Catch specific errors, reply politely | Safety net |

Ai Agents Workshop · Level 1 · Day 2 tutorial, prepared 18 November 2026. Bot replies in the simulators are typical examples written to show each idea, not live model output; real replies vary. Token counts are estimates (about 4 characters per token).
