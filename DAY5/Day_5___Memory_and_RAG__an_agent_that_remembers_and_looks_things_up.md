Ai Agents Workshop · Level 2 Single agent · Day 5 (session 3 of 3)

# Memory and RAG: an agent that remembers and looks things up

Today the Sweet Crumbs agent learns two things. It **remembers each customer's conversation** on its own, and it **searches the bakery's policies** instead of carrying them all in the prompt. That second skill, called RAG, is how real assistants answer from company documents without making things up. By the end of today, your single agent is complete.

2 hours · 1 session · Trainer 70% · Students 30% · Runs in Google Colab · Case study: Sweet Crumbs Home Bakery

## Today at a glance

Topics 1–2 are about **remembering the conversation**. Topics 3–7 are about **finding the right facts** (RAG). Topic 8 puts everything from Days 3–5 together and checks that each student's single agent is complete.

1. [**01**Three kinds of memoryChat, customer, knowledge · 10 min](#t1)
2. [**02**Conversation memory: threadscheckpointer + thread\_id · 15 min](#t2)
3. [**03**Why not put it all in the prompt?Cost and focus · 10 min](#t3)
4. [**04**EmbeddingsMeaning as numbers · 15 min](#t4)
5. [**05**Vector database: ChromaDBSearch by meaning · 15 min](#t5)
6. [**06**ChunkingCut documents into the right pieces · 10 min](#t6)
7. [**07**RAG: retrieve, then answerThe search\_faq tool · 15 min](#t7)
8. [**08**Single-agent sign-offEverything from Days 3–5 · 10 min](#t8)

> **Where we are in the case study**
>
> After Day 4 the agent can check prices and hours and save orders. But customers also ask about **delivery, payment, cancellations, photo cakes and allergies**, and they expect the bot to remember what they said a minute ago. Today we add both. Tomorrow (Day 6) we start Level 3: several agents working together.

## 01 ·Three kinds of memory

An agent can remember three different things: this conversation, facts about a customer, and the business's documents.

| Kind | What it holds | How long | Sweet Crumbs example | We build it |
| --- | --- | --- | --- | --- |
| **Conversation memory** (short-term) | The messages in this chat | One conversation | "Ravi asked for 2 plum cakes a minute ago" | Today (topic 2) |
| **Customer memory** (long-term) | Facts saved across chats | Weeks or months | "Ravi always orders eggless" | Idea only today; saved in a sheet later |
| **Knowledge** | The business's documents | Until the documents change | "Delivery is free above Rs 1,000" | Today (topics 3–7, RAG) |

*[Interactive widget in the HTML version: Which kind of memory is this?]*

> **Real world**
>
> A good support agent at a phone company uses all three: they remember what you said earlier in the call, they can see your account history, and they look up the company's policy document before promising anything.

> **Analogy**
>
> A shopkeeper's **notepad** during a phone call (conversation), the **customer register** (customer memory), and the **policy file** on the shelf (knowledge).

*[Animated video in the HTML version: Watch: three kinds of memory]*

> **Remember**
>
> - Conversation = this chat. Customer = facts across chats. Knowledge = documents.
> - Each needs a different tool: threads, a database or sheet, and RAG.

#### Check yourself

**1. "Photo cakes need 48 hours' notice" is which kind of memory?**

- A Conversation memory
- B Customer memory
- **C Knowledge ✓**
- D None; the model already knows it

*Why:* It's a business policy that applies to everyone: knowledge, kept in documents.

**2. "Sravani is allergic to nuts", remembered next month, is…**

- A Conversation memory
- **B Customer (long-term) memory ✓**
- C Knowledge
- D The system prompt

*Why:* It's about one customer and must last across conversations: long-term memory.

## 02 ·Conversation memory: checkpointer and thread\_id

Instead of keeping a history list yourself, give the agent a **checkpointer**. It saves each conversation under a **thread\_id**, one per customer chat.

On Days 2 and 4 you kept `history` in a variable and passed it back every time. That works for one customer. With many customers chatting at once, you need one separate history for each. LangChain does this for you: pass a checkpointer when creating the agent, and a `thread_id` with every message.

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(model=llm, tools=[get_price, is_open, log_order],
                     system_prompt=SYSTEM, checkpointer=InMemorySaver())

def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke({"messages": [{"role": "user", "content": text}]}, config)
    return result["messages"][-1].content

chat("ravi", "Hi, I'm Ravi. I want 2 plum cakes.")
chat("sravani", "Hello! Do you make cupcakes?")
chat("ravi", "Make them eggless please.")      # remembers: the plum cakes
```

Now you send only the **new** message. The checkpointer finds that thread's earlier messages and adds them. `InMemorySaver` keeps them in Colab's memory, so they are lost when the runtime restarts; in Week 2 we can save them to a file or database.

*[Interactive widget in the HTML version: Two customers, two threads]*

> **Real world**
>
> WhatsApp Business shows each customer's chat separately, and an agent replying in one chat never mixes up another customer's order. A `thread_id` is the same idea: one per conversation. In Week 2 the Telegram chat ID becomes the thread\_id.

> **Analogy**
>
> **Email threads**: every reply in a thread sits with the earlier ones, and two different threads never get mixed, even with the same subject.

*[Animated video in the HTML version: Watch: one thread per customer]*

> **Remember**
>
> - `checkpointer=InMemorySaver()` when creating the agent.
> - `config={"configurable": {"thread_id": ...}}` with every call; same id = same conversation.

#### Check yourself

**1. Ravi and Sravani chat at the same time. How do you stop the agent mixing up their orders?**

- **A Use a different thread\_id for each customer ✓**
- B Use a bigger model
- C Put both names in the system prompt
- D Turn off memory

*Why:* Each thread\_id has its own saved history. Different customers, different threads.

**2. You restart the Colab runtime and Ravi's earlier messages are gone. Why?**

- A The thread\_id expired
- B The model deleted them
- C Groq has a 1-hour limit
- **D InMemorySaver keeps threads only in the computer's memory ✓**

*Why:* In-memory means lost on restart. To keep threads, use a checkpointer that saves to a file or database.

## 03 ·Why not put everything in the prompt?

With 10 facts, the prompt is fine. With hundreds of policies, sending all of them on every message wastes money and buries the one fact that matters.

Remember Day 1: you pay for every input token on **every call**, and an agent makes several calls per question. A 30-page policy document in the system prompt is paid for again and again, even when the customer only asks about candles. Long prompts are also slower, and the model can miss the important line among many unrelated ones. The better way: **find the 2–3 relevant facts first, and send only those**.

*[Interactive widget in the HTML version: Everything in the prompt vs only what's relevant]*

> **Real world**
>
> Companies that build assistants over thousands of help-centre articles or legal documents don't paste them all into every call. They store them, search for the few relevant pieces, and send only those. That's the approach we use from today.

> **Analogy**
>
> You don't carry the **whole library** to the exam. You carry an **index**, find the right page, and bring only that page to the desk.

*[Animated video in the HTML version: Watch: carry the index, not the library]*

> **Remember**
>
> - Few facts → prompt is fine. Many facts → search first, send only the relevant ones.
> - Less to read = cheaper, faster, more focused answers.

#### Check yourself

**1. Why is a 30-page policy document in the system prompt a bad idea?**

- A Models can't read policies
- **B You pay for all of it on every call, and the relevant line gets buried ✓**
- C System prompts can only be one line
- D It makes the temperature higher

*Why:* Every call resends the whole prompt. Most of it is irrelevant to each question, so it costs more and helps less.

**2. Sweet Crumbs has only 8 short facts. What's the sensible choice today?**

- A Build a large search system immediately
- B Give the model no facts at all
- **C Keeping them in the prompt is fine; switch to search as the documents grow ✓**
- D Retrain the model

*Why:* Use the simplest option that works (Day 3). We learn RAG today because real businesses quickly collect more documents.

## 04 ·Embeddings: meaning as numbers

An embedding turns a piece of text into a list of numbers. Texts with similar *meaning* get similar numbers, even if they use different words.

"Do you deliver?" and "Can you send the cake to my house?" share almost no words, but they mean nearly the same thing. A keyword search would miss the link; embeddings catch it. An **embedding model** (a small, cheap model, different from the chat model) turns each sentence into a few hundred numbers, like coordinates. Close coordinates = close meaning. The closeness score is often called **similarity**.

*[Interactive widget in the HTML version: A map of meaning (simplified to 2 dimensions)]*

> **Real world**
>
> When you search a shopping app for "something to keep my phone safe" and it shows phone cases, or a music app suggests songs that feel similar, embeddings are usually doing the work behind the scenes.

> **Analogy**
>
> A **supermarket layout**: things that belong together sit on nearby shelves (soaps near shampoos, rice near dal). Embeddings put sentences on a "shelf map" so that similar meanings sit close together.

*[Animated video in the HTML version: Watch: meaning becomes a map]*

> **Remember**
>
> - Embedding = text → list of numbers that captures meaning.
> - Similar meaning → nearby numbers, even with different words. Real embeddings have hundreds of dimensions, not 2.

#### Check yourself

**1. Which pair would have the most similar embeddings?**

- **A "Do you deliver?" and "Can you send it to my home?" ✓**
- B "Do you deliver?" and "Do you make eggless cakes?"
- C "Plum cake price" and "Opening hours on Sunday"
- D "Cash or UPI?" and "Is it nut-free?"

*Why:* A has different words but the same meaning: getting the cake to the customer. That's exactly what embeddings capture.

**2. What is an embedding?**

- A A summary of the text in fewer words
- B A translation into English
- C The text split into tokens
- **D A list of numbers that represents the text's meaning ✓**

*Why:* Tokens are pieces of text (Day 1); an embedding is a list of numbers for the meaning of a whole piece of text.

## 05 ·A vector database: ChromaDB

A vector database stores each text with its embedding, and finds the texts closest in meaning to a question.

**ChromaDB** is a free vector database that runs inside Colab. You give it texts; it makes the embeddings for you with a small built-in model (no API key needed), stores them, and answers "which texts are most similar to this question?".

```python
import chromadb

client = chromadb.Client()                                   # an in-memory database
faq = client.get_or_create_collection(name="sweet_crumbs_faq")   # like a table

faq.add(
    ids=["delivery", "payment", "photo_cake"],
    documents=[
        "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",
        "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
        "Photo cakes and custom designs need 48 hours' notice.",
    ],
)

results = faq.query(query_texts=["Can you send the cake to my house?"], n_results=2)
print(results["documents"][0])    # the 2 closest texts, best match first
```

*[Interactive widget in the HTML version: Search the bakery's 12 facts by meaning]*

> **Real world**
>
> Help centres, legal research tools and internal company assistants keep their documents in vector databases so staff can ask questions in plain language. Sweet Crumbs' version is small: one collection of FAQs and policies.

> **Analogy**
>
> A **librarian who knows what every book is about**. You don't need the exact title; describe what you want and they bring the three most useful books.

*[Animated video in the HTML version: Watch: store, then search by meaning]*

> **Remember**
>
> - `get_or_create_collection` → `.add(ids, documents)` → `.query(query_texts, n_results)`.
> - Results come as lists of lists: `results["documents"][0]` is for your first question.

#### Check yourself

**1. What does faq.query(query\_texts=["..."], n\_results=3) return?**

- A A written answer from the chat model
- **B The 3 stored texts closest in meaning to the question ✓**
- C Every stored text
- D Only texts containing the exact same words

*Why:* A vector database finds; it doesn't write answers. Writing comes in the next step, RAG.

**2. Why does ChromaDB find "We deliver within 5 km…" for "Can you send the cake to my house?"**

- A Both contain the word "cake"
- B It was the first fact added
- **C Their embeddings are close because the meanings are close ✓**
- D The chat model told it to

*Why:* It compares meanings (embeddings), not words. That's the advantage over keyword search.

## 06 ·Chunking: cut documents into the right pieces

Long documents are split into small pieces called **chunks** before they are stored. Each chunk should hold one idea.

If you store a whole 10-page policy as one item, every search returns all 10 pages, which defeats the purpose. If you cut it too small, a sentence gets split and loses its meaning. Good chunks are a few sentences about **one topic**. A small **overlap** (repeating a little text between neighbouring chunks) stops important sentences being cut in half.

```python
def chunk(text: str, size: int = 300, overlap: int = 50) -> list[str]:
    """Split text into pieces of about `size` characters that overlap by `overlap`."""
    pieces, start = [], 0
    while start < len(text):
        pieces.append(text[start:start + size])
        start += size - overlap
    return pieces
```

For Sweet Crumbs the easiest chunking is natural: **one FAQ = one chunk**. For long PDFs, libraries such as LangChain's text splitters cut by paragraphs and sentences for you.

*[Interactive widget in the HTML version: Try different chunk sizes on the bakery's policy page]*

> **Real world**
>
> When a college puts its 80-page student handbook into a chatbot, chunking decides whether "What is the attendance rule?" returns the attendance paragraph or a random mix of fee rules and hostel timings.

> **Analogy**
>
> **Cutting a cake into slices**: one giant slice is too much for one guest, crumbs are useless. Neat slices, each with a bit of every layer, are just right.

*[Animated video in the HTML version: Watch: slicing a document]*

> **Remember**
>
> - One chunk ≈ one idea, a few sentences.
> - Too big → mixed topics; too small → broken meaning. A little overlap helps.

#### Check yourself

**1. You store a 20-page handbook as one chunk. What goes wrong?**

- A ChromaDB refuses to store it
- B The embedding becomes more accurate
- C Nothing
- **D Every search returns the whole handbook, so you're back to stuffing the prompt ✓**

*Why:* Retrieval only helps if it can return a small, focused piece.

**2. Why add a small overlap between chunks?**

- **A So a sentence cut at a boundary still appears whole in one chunk ✓**
- B To make more chunks for no reason
- C To save tokens
- D Because ChromaDB requires it

*Why:* Overlap repeats a little text so that important lines near the cut aren't lost.

## 07 ·RAG: retrieve, then answer

RAG = **R**etrieval-**A**ugmented **G**eneration: find the relevant facts, add them to the prompt, then let the model answer from them.

1. **Retrieve:** search the vector database with the customer's question.
2. **Augment:** put the top results into the prompt as "facts you may use".
3. **Generate:** the model answers *only* from those facts, or says it will check with the owner.

With an agent, the cleanest way is to make retrieval a **tool**. The agent decides when a question is about a policy and calls it:

```python
@tool
def search_faq(question: str) -> str:
    """Search Sweet Crumbs' policies and FAQs: delivery, payment, cancellation,
    photo cakes, allergens, storage, candles and messages on cakes.
    Use for any question about rules or policies, not for prices or opening hours."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])
```

And one line in the system prompt's RULES: *"For policy questions, use search\_faq and answer only from what it returns. If the answer isn't there, say you'll check with the owner."*

*[Interactive widget in the HTML version: Same question, with and without RAG]*

> **Real world**
>
> Remember the airline chatbot from Day 1 that promised a refund the real policy didn't allow? RAG is the standard fix: the assistant reads the actual policy before answering, and companies can update the documents without changing the model.

> **Analogy**
>
> An **open-book exam** with a strict rule: write only what's in the book, and if it isn't there, say "not in the book". No bluffing.

*[Animated video in the HTML version: Watch: retrieve, augment, generate]*

> **Remember**
>
> - Retrieve → augment → generate. RAG adds knowledge without retraining.
> - Always allow "not found → I'll check with the owner". Update the documents, not the model.

#### Check yourself

**1. The bakery changes its delivery charge from Rs 50 to Rs 60. With RAG, what do you update?**

- A Retrain the model
- B Change the model name
- **C The delivery fact stored in ChromaDB ✓**
- D Nothing; the model will find out

*Why:* Knowledge lives in the documents. Update the fact (same id) and the next answer uses it.

**2. A customer asks "Do you sell biryani?" and search\_faq returns nothing relevant. What should the agent say?**

- A Make up a biryani price
- **B Say it's not something the bakery offers, or that it will check with the owner ✓**
- C Return the delivery policy anyway
- D Stop replying

*Why:* Answer only from what was retrieved. When nothing fits, say so honestly.

## 08 ·Single-agent sign-off

Brain, instructions, tools, memory and knowledge: your single agent is complete. Check it can handle every kind of customer message.

| Part (Day 3) | What you built | Day |
| --- | --- | --- |
| Brain | `ChatGroq`, low temperature | 3 |
| Instructions | System prompt: Role · Facts · Rules · Format | 2–3 |
| Tools | `get_price`, `is_open`, `log_order`, `search_faq` | 4–5 |
| Memory | Checkpointer + thread\_id per customer | 5 |
| Knowledge | ChromaDB of FAQs and policies (RAG) | 5 |
| Checks | Pydantic inside `log_order`; tests.csv with a pass rate | 3–4 |

*[Interactive widget in the HTML version: Which part of the agent handles each message?]*

> **Real world**
>
> Many useful business assistants are exactly this: one agent with a few tools, conversation memory and a searchable knowledge base. Before adding more agents (Level 3), make sure one agent works well and is tested.

> **Analogy**
>
> A **new employee after probation**: knows the rules, can use the billing system, remembers regular customers and checks the policy file before promising anything. Now they're ready to join a team.

*[Animated video in the HTML version: Watch: the complete single agent]*

> **Remember**
>
> - Prices and hours → tools. Policies → search\_faq. Earlier messages → thread memory. Saving → log\_order.
> - Test every kind of message before moving to multiple agents.

#### Check yourself

**1. "Can I cancel my order tomorrow morning?" Which tool should the agent use?**

- **A search\_faq ✓**
- B get\_price
- C is\_open
- D log\_order

*Why:* Cancellation is a policy question: search the FAQs and answer from them.

**2. Before building multiple agents (Level 3), what should you be sure of?**

- A That you're using the biggest model
- B That the system prompt is as long as possible
- C That every fact is in the prompt
- **D That the single agent works and passes its tests ✓**

*Why:* A team of agents is only as good as each member. Get one right first.

## Today's build: the complete Sweet Crumbs single agent

Start from your Day 4 notebook (setup, tools and the Orders sheet). Add these cells after it.

### Cell 1 · Install and load the bakery's knowledge

```python
!pip install -q chromadb
import chromadb

FAQS = {
    "delivery":     "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",
    "payment":      "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",
    "photo_cake":   "Photo cakes and custom designs need 48 hours' notice.",
    "notice":       "Regular orders need 24 hours' notice.",
    "eggless":      "All our cakes have eggless versions at the same price.",
    "allergens":    "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",
    "storage":      "Keep cakes in the fridge and eat them within 3 days.",
    "message":      "A message on the cake is free, up to 20 letters.",
    "candles":      "Candles are free with every cake.",
    "discounts":    "Bulk-order discounts need the owner's approval.",
    "pickup":       "Pickup is during opening hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",
}

client = chromadb.Client()
faq = client.get_or_create_collection(name="sweet_crumbs_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))   # upsert = add or update
print(faq.count(), "facts stored")
print(faq.query(query_texts=["Can you send the cake to my house?"], n_results=2)["documents"][0])
```

### Cell 2 · The search\_faq tool

```python
@tool
def search_faq(question: str) -> str:
    """Search Sweet Crumbs' policies and FAQs: delivery, payment, cancellation,
    photo cakes, allergens, storage, candles and messages on cakes.
    Use for any question about rules or policies, not for prices or opening hours."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])
```

### Cell 3 · The agent with memory

```python
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

SYSTEM = """ROLE:   You are the friendly assistant for Sweet Crumbs Home Bakery.
RULES:  Use get_price for prices and is_open for timings; never guess them.
        For any policy question, use search_faq and answer ONLY from what it returns.
        If the answer isn't there, say "I'll check with the owner."
        Before log_order, make sure you have name, item, quantity and pickup date; ask if missing.
FORMAT: Under 60 words, friendly, English or Telugu matching the customer."""

agent = create_agent(model=llm, tools=[get_price, is_open, log_order, search_faq],
                     system_prompt=SYSTEM, checkpointer=InMemorySaver())

def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": text}]}, config)
        return result["messages"][-1].content
    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."

print(chat("ravi", "Hi, I'm Ravi. Do you deliver? My order is about Rs 1,300."))
print(chat("ravi", "Does the plum cake have nuts?"))
print(chat("sravani", "Can I cancel tomorrow morning if I pick up tomorrow evening?"))
print(chat("ravi", "What's my name, and will I pay for delivery?"))   # memory + RAG together
```

### Cell 4 · Add today's questions to your tests

```python
%%writefile -a tests.csv
Do you deliver?,5 km
Is the plum cake nut-free?,nuts
How much notice for a photo cake?,48
Can I pay by UPI?,UPI
Do you sell biryani?,check with the owner
```

Run `run_tests()` from Day 3 again. For the tests, a fresh thread per question keeps them independent.

> **Test it like a customer**
>
> Ask a policy question in your own words (not the FAQ's words), ask something not in the FAQs, and ask a follow-up that depends on your previous message. Then switch thread\_id and check the agent doesn't remember the other customer.

### Your 30%: do it yourself

1. **Your knowledge:** load the 15–20 facts you wrote for homework into a ChromaDB collection for your business, one fact per chunk.
2. **Your search tool:** write `search_…` with a docstring that lists the topics it covers.
3. **Your agent:** add it to your Day 4 agent with a checkpointer; test with two different thread\_ids.
4. **Break it:** ask something your documents don't cover. Does it say it will check, or does it make something up? Fix the RULES if needed.
5. **Sign-off:** run all your tests and write the pass rate in your notebook. Aim for at least 80%.

> **Before Day 6**
>
> Draw, on paper, the steps your business follows for one customer request (for example: question → answer, or order → check → save → confirm). Tomorrow we turn that drawing into a LangGraph workflow, the first step to multiple agents.

## Summary: Day 5 in one table

| Idea | One line | Analogy |
| --- | --- | --- |
| Three kinds of memory | Conversation, customer, knowledge | Notepad, register, policy file |
| Threads | Checkpointer + one thread\_id per conversation | Email threads |
| Not everything in the prompt | Search first, send only what's relevant | An index, not the whole library |
| Embeddings | Text → numbers; similar meaning, nearby numbers | Supermarket shelves |
| Vector database | Store texts, find closest by meaning | A librarian who knows every book |
| Chunking | One idea per chunk, small overlap | Neat cake slices |
| RAG | Retrieve → augment → generate; "not found" is allowed | Open-book exam, no bluffing |
| Sign-off | Brain, instructions, tools, memory, knowledge, tests | Employee after probation |

Ai Agents Workshop · Level 2 · Day 5 tutorial, prepared 19 November 2026. Code follows the LangChain short-term memory documentation (`InMemorySaver`, `thread_id`) and the ChromaDB getting-started guide as of November 2026; run the build once before class. Sweet Crumbs' policies are invented for the case study. Similarity scores, the 2D meaning map and agent replies in the simulators are simplified for teaching, not real output.
