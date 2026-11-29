Ai Agents Workshop · Level 1 Fundamentals · Day 1 of 2

# How LLMs work, and your first API call

Everything you need before building agents: what a large language model really does, why it behaves the way it does, and the five lines of Python that let you use one. Each topic has a real-world example, an analogy, a picture, a short animated video and two quick questions.

2 hours · 1 session · Trainer 90% · Students 10% · Runs in Google Colab · Case study: Sweet Crumbs Home Bakery

## Today at a glance

Nine short topics, in order. Topics 1–8 build the mental model; topic 9 is the code. Every topic ends with two questions; your score is kept in the side panel.

1. [**01**Why AI is everywhere nowAPIs changed everything · 10 min](#t1)
2. [**02**What an LLM doesNext-token prediction · 10 min](#t2)
3. [**03**TokensThe unit of cost and limits · 10 min](#t3)
4. [**04**TemperatureThe creativity dial · 10 min](#t4)
5. [**05**No memoryWhy the app resends the chat · 10 min](#t5)
6. [**06**Context windowThe token budget per call · 10 min](#t6)
7. [**07**HallucinationConfident but wrong, and the fix · 15 min](#t7)
8. [**08**The AI engineerYour job, and the 4-step pattern · 10 min](#t8)
9. [**09**Your first API callLine by line in Colab · 25 min](#t9)

> **The case study for the whole workshop**
>
> **Sweet Crumbs Home Bakery** takes cake orders on chat, writes them in a notebook and answers the same questions all day. Over the workshop we build it an AI team: a Marketing agent, a Sales & Support agent and an Operations agent. Today we lay the first brick: one API call that answers a bakery question.

## 01 ·Why is AI suddenly everywhere?

AI is 70 years old. What is new is that anyone can use a powerful model with a few lines of code.

For decades, building AI meant collecting data, hiring PhDs and training your own model for months. Two shifts changed that. First, **one general model now does a thousand jobs**: the same model writes, summarises, translates and explains code. Second, **the barrier collapsed**: AI companies run the giant models on their servers and rent them out through an **API** (your code sends a request, their server sends an answer). Apps built this way are called **wrappers**.

Seventy years of AI compressed: the engine arrived in 2017, public access in 2022, and today you build on top of it.

> **Real world**
>
> The "Ask" button in a shopping app, a college fee-enquiry bot, a resume checker on a job site: most of these are small teams calling a model through an API, not companies that trained their own AI. At Sweet Crumbs, the owner will never train a model; we will rent one for a few paise a day.

> **Analogy**
>
> **Swiggy instead of running a restaurant.** Earlier, to sell biryani you needed your own kitchen. Now you order through Swiggy: the AI companies run the "kitchen" (the model), you place the order (the API call) and build your own brand on top, like a cloud kitchen.

*[Animated video in the HTML version: Watch: 70 years of AI in half a minute]*

> **Remember**
>
> - 2017 Transformer = the engine; Nov 2022 ChatGPT = AI goes public.
> - You don't build the model; you call it through an API.

#### Check yourself

**1. What is the main reason students can build AI apps today?**

- A AI was invented in 2022
- B Every laptop now has a powerful GPU
- **C Ready-made models can be used through an API with a few lines of code ✓**
- D Training your own model became free

*Why:* AI is decades old and training is still expensive. What changed is access: you call someone else's model through an API.

**2. A startup builds a resume checker on top of OpenAI's model. This kind of app is called a…**

- A Foundation model
- **B Wrapper ✓**
- C Transformer
- D Training pipeline

*Why:* A wrapper is your app wrapped around someone else's model, like a cloud kitchen built on Swiggy.

## 02 ·What an LLM really does

An LLM does one thing: it predicts the next piece of text, again and again, in a loop.

**LLM = Large Language Model.** Give it some text and it scores every possible next piece (token), picks one, adds it to the text and repeats until it decides to stop. Chatting, coding, summarising and translating are all built on this single skill.

Generation is a loop. That is why ChatGPT's reply appears word by word: you are watching the loop run.

What is the capital of India? →

Press **Next step** to walk through one turn of the loop.

> **Real world**
>
> Your phone keyboard suggesting the next word on WhatsApp, and Gmail finishing your sentence in grey, are small versions of the same idea. When ChatGPT's reply appears word by word, you are watching the loop run.

> **Analogy**
>
> **Super-autocomplete**, or a game of *antakshari*: each new word must fit naturally after the ones before it, played thousands of times per answer.

*[Animated video in the HTML version: Watch: one turn of the next-token loop]*

> **Remember**
>
> - Predict the next token → add it → repeat.
> - No hidden database of answers: every reply is generated, piece by piece.

#### Check yourself

**1. At its core, what does an LLM do?**

- **A Predicts the next token, one at a time, in a loop ✓**
- B Searches Google and copies the best answer
- C Looks up answers in a fixed database
- D Understands meaning exactly like a human

*Why:* Everything an LLM writes comes from next-token prediction repeated many times.

**2. Why does ChatGPT's answer appear word by word instead of all at once?**

- A To look more human
- B Because the internet is slow
- C It types the answer it already stored
- **D The answer is being generated one token at a time ✓**

*Why:* Each token is produced by one turn of the loop; streaming shows you each one as soon as it exists.

## 03 ·Tokens: the unit of everything

A model reads and writes tokens, pieces of words. You pay per token and every limit is counted in tokens.

Common words are one token ("the", "cake"); rare words are split into pieces ("unbelievableness" → "un" + "believ" + "able" + "ness"). **Rule of thumb: 1 token ≈ ¾ of an English word**, so 300 words ≈ 400 tokens. Sub-word pieces keep the vocabulary to a fixed size (about 100,000 pieces) yet can spell any word, even one invented tomorrow.

*[Interactive widget in the HTML version: Token playground: type and watch the text split]*

> **Real world**
>
> AI providers price per million tokens, separately for input and output. A Telugu or Hindi chatbot needs more tokens than an English one for the same message, so it costs more to run. When we price the Sweet Crumbs bot, tokens are the number we multiply.

> **Analogy**
>
> **Lego bricks.** You don't need a special brick for every toy; a standard set builds anything. Tokens are the Lego bricks of language.

*[Animated video in the HTML version: Watch: how text becomes tokens]*

> **Remember**
>
> - Token ≈ ¾ word ≈ 4 characters (English).
> - Cost and limits are in tokens; Indian languages use more of them.

#### Check yourself

**1. About how many tokens is a 300-word English paragraph?**

- A About 100
- B About 225
- **C About 400 ✓**
- D About 1,200

*Why:* 1 token ≈ ¾ word, so 300 ÷ 0.75 ≈ 400 tokens. It's always an estimate.

**2. The same customer message is sent in English and in Telugu. What usually happens?**

- A Both use exactly the same number of tokens
- **B Telugu uses more tokens, so it costs more ✓**
- C Telugu uses fewer tokens because the script is shorter
- D Tokens only matter for English

*Why:* Tokenizers learn mostly from English text, so other scripts are split into more pieces. Plan for this when pricing an app.

## 04 ·Temperature: the creativity dial

Temperature decides how adventurous the model is when it picks the next token.

The model gives every possible next token a probability. **Low temperature** (0–0.3) almost always picks the top choice: focused and repeatable. **High temperature** (around 1.0) spreads the chance out: varied and creative. That is why the same question can get different answers.

*[Interactive widget in the HTML version: Temperature dial: drag it, then sample]*

> **Real world**
>
> A bank's support bot or a fee-enquiry bot runs at low temperature: the answer must be the same and correct every time. An Instagram caption generator runs high so every caption is different. At Sweet Crumbs, prices and orders use 0.2; Marketing's festival posts can use 1.0.

> **Analogy**
>
> A **strict exam evaluator** (low) accepts only the textbook answer. A **creative-writing teacher** (high) welcomes surprising answers.

*[Animated video in the HTML version: Watch: the temperature dial in action]*

> **Remember**
>
> - Facts, prices, scoring → low (0–0.3). Chat → ≈0.7. Ideas, posts → ≈1.0.

#### Check yourself

**1. Which temperature suits a bot that answers students' fee and timing questions?**

- **A 0–0.3 ✓**
- B About 1.0
- C 1.5–2.0
- D It makes no difference

*Why:* Fee answers must be correct and identical every time, so keep the dial low.

**2. Your resume scorer gives a slightly different score each time for the same resume. What should you change first?**

- A Use a bigger model
- B Send the resume twice
- **C Set temperature to 0 ✓**
- D Raise the temperature

*Why:* Variation for the same input comes from sampling. Temperature 0 makes the pick as consistent as possible.

## 05 ·The model has no memory

Between calls, an LLM forgets everything. Chat apps only look like they remember because the app resends the whole conversation every time.

Each API call is independent. If you say "My name is Ravi" in one call and ask "What is my name?" in the next, the model has no idea. ChatGPT seems to remember because the **ChatGPT app** keeps your conversation and sends all of it with every new message. In your own chatbot, **your code** must do this.

The server stays stateless; the caller keeps an append-only conversation log and replays it on every call.

*[Interactive widget in the HTML version: Watch the history list grow]*

> **Real world**
>
> When a support chat says "As you mentioned earlier…", that's the app replaying the history, not the model recalling it. If Sweet Crumbs' bot forgets which cake Ravi ordered two messages ago, the bug is in our code, not in the model.

> **Analogy**
>
> A **doctor who never remembers patients**. You still get good treatment because the **receptionist hands over your full case file** at every visit. The doctor is the model; the receptionist is your code.

*[Animated video in the HTML version: Watch: the doctor who forgets every patient]*

> **Remember**
>
> - The model is stateless. Memory = your code resending the history.
> - Longer history = more tokens on every call = more cost.

#### Check yourself

**1. How does a chatbot "remember" your name from earlier in the chat?**

- A The model saves it in its memory
- **B The app sends the earlier messages again with the new one ✓**
- C The model is retrained after every message
- D The API key stores your name

*Why:* The model forgets; the app keeps the conversation and resends it every call.

**2. Your bot forgets the customer's name after every message. What is the most likely bug?**

- A The temperature is too low
- B The model is too small to remember
- C The API key expired
- **D The code sends only the newest message, not the history ✓**

*Why:* If the history isn't in the messages list, the model never sees it. Append each question and reply, and send the whole list.

## 06 ·The context window: the size of the desk

The context window is the most tokens one call can hold: instructions, history, documents and the reply, together.

Every model has a fixed limit, for example 128,000 tokens. Everything you send **and** the answer must fit inside it. Fill it too much and the request is rejected or the reply is cut short. A fuller window is also slower and costs more, because you pay for every input token on every call.

*[Interactive widget in the HTML version: Fill the context window (128,000 tokens)]*

> **Real world**
>
> Students paste a whole 300-page PDF, or 50 job descriptions at once, and the tool fails or answers badly. The fix engineers use: send one document at a time, keep only the relevant part, and summarise old chat. Sweet Crumbs' menu and rules are short, so they fit easily.

> **Analogy**
>
> A **5-litre bottle**: you can't pour in more than 5 litres, and the bottle must also hold the reply. Fill it to the top with input and there's no room left for the answer.

*[Animated video in the HTML version: Watch: filling the context window]*

> **Remember**
>
> - One budget: instructions + history + documents + answer.
> - Too much → rejected or cut off. Send less, smarter.

#### Check yourself

**1. What must fit inside the context window of a single call?**

- A Only the user's question
- B Only the answer
- **C System message, history, documents and the answer together ✓**
- D Everything the model learned in training

*Why:* The window is one budget shared by everything sent plus the reply.

**2. A student pastes 50 job descriptions in one prompt and the reply gets cut off. Best fix?**

- **A Process one JD at a time and combine the results ✓**
- B Raise the temperature
- C Paste them twice so the model notices
- D Remove the system message only

*Why:* Too much input leaves no room for the answer. Split the work into smaller calls.

## 07 ·How it learned, and why it sometimes lies confidently

The model learned to write text that sounds right, not to check what is true. That gap is called hallucination.

**Self-supervision:** take any sentence from the internet, hide a word and ask the model to guess it. The original sentence is the answer key, so no human labelling is needed. Doing this billions of times, the model picks up grammar, facts and common sense as a side-effect. Try being the model:

*[Interactive widget in the HTML version: Be the model: fill in the blank]*

The catch: it learned what is **plausible**, not what is **true**. Ask about something it has never seen, such as your bakery's delivery policy, and it may confidently invent an answer. The fix is to **give it the facts at question time** and tell it to answer only from them (this is called **RAG**, and it is not retraining).

RAG means pasting the relevant facts into the prompt at question time, like an open-book exam. It is not retraining the model.

> **Real world**
>
> In 2024, a Canadian tribunal ordered Air Canada to compensate a customer after the airline's website chatbot told him he could claim a bereavement discount after travelling. The airline's actual policy said he couldn't. The company was held responsible for its chatbot's wrong answer. For Sweet Crumbs, a made-up "same-day delivery" promise would be the same kind of mistake.

> **Analogy**
>
> A student in a viva who **bluffs smoothly** instead of saying "I don't know". RAG turns the viva into an **open-book exam**: the answer is on the page in front of them.

*[Animated video in the HTML version: Watch: a confident wrong answer, and the fix]*

> **Remember**
>
> - Hallucination = confident, fluent, wrong.
> - Fixes: give the facts (RAG), allow "not found", low temperature, verify anything sent to a customer.

#### Check yourself

**1. Why does an LLM sometimes give a confident but wrong answer?**

- A It is programmed to lie when unsure
- **B It learned to produce plausible text, not to check facts ✓**
- C Its internet connection failed
- D The temperature is always 2.0

*Why:* Training rewarded likely-sounding text. Without the real facts, likely-sounding can be wrong.

**2. The bakery bot invents delivery charges. What is the best fix?**

- A Retrain the model on bakery data
- B Raise the temperature
- **C Put the real delivery policy in the prompt and say "if it's not here, say you'll check" ✓**
- D Ask the question twice

*Why:* Give the facts at question time (RAG) and allow "not found". No retraining needed.

## 08 ·The AI engineer: where you fit

An AI engineer builds real products on top of ready-made models, without training those models.

Someone else builds the model; you build the product around it. Your daily work: **pick the model** (good, fast and cheap enough), **write the prompts**, **give it the right context**, **control cost**, **make it reliable** and **ship it** as a web app, Android app or Telegram bot.

The AI engineer builds the car around an engine someone else built, and is increasingly a software engineer who also speaks fluent "model".

Every AI product, from a coding assistant to a bakery order bot, follows the same four steps:

A coding tool, a legal-document reader and an order chatbot differ only in step 2 (the context) and step 4 (the interface).

> **Real world**
>
> Sweet Crumbs in the four steps: **connect** to a model on Groq · **give context**: menu, prices, rules · **get the answer**: "Yes, all our cakes come eggless" · **wrap it** in a Telegram bot. The same steps build a tuition-centre bot or a resume matcher; only the context and the interface change.

> **Analogy**
>
> A **film director** doesn't build cameras. They pick actors (models), write the script (prompts), set the scene (context), keep the budget (tokens) and deliver the film (the product).

*[Animated video in the HTML version: Watch: the 4 steps behind every AI product]*

> **Remember**
>
> - Engine = model (ML engineers). Car = product (you). Road = app and servers (software engineers).
> - Connect → context → answer → interface.

#### Check yourself

**1. What does an AI engineer mainly do?**

- A Train new models from scratch on GPUs
- B Design computer chips
- C Only write prompts
- **D Build products on existing models: prompts, context, cost, reliability ✓**

*Why:* The AI engineer builds the car around someone else's engine.

**2. A tuition-centre bot and the Sweet Crumbs bot are built the same way. What mainly changes between them?**

- A The programming language
- **B The context (facts, rules) and the interface ✓**
- C The model must be retrained for each
- D Nothing at all

*Why:* Steps 1 and 3 stay the same; step 2 (the context) and step 4 (the interface) are what make each product different.

## 09 ·Your first API call, line by line

Four steps: bring the tools → unlock your key → set up the client → ask and print.

### Step 0 · Put your key in Colab Secrets

1. Get a free key at **console.groq.com → API Keys**. Your key is your password and your bill: never share it.
2. In Colab, click the **key icon** in the left bar → **Add new secret** → name `GROQ_API_KEY`, paste the key, switch on **Notebook access**.
3. Never paste the key into the code. A key on GitHub is found by bots within minutes.

### The program

```python
!pip install -q openai                           # once per Colab session

from google.colab import userdata                # reads Colab Secrets
from openai import OpenAI                        # the client class

client = OpenAI(
    api_key=userdata.get("GROQ_API_KEY"),        # who you are, who pays
    base_url="https://api.groq.com/openai/v1",   # send requests to Groq, not OpenAI
)

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",                  # which model answers
    messages=[
        {"role": "system", "content": "You are a funny joker"},
        {"role": "user",   "content": "tell me a joke"},
    ],
)
print(response.choices[0].message.content)       # the reply text
```

| Line | What it does | Analogy |
| --- | --- | --- |
| `pip install openai` | Installs the library that talks to OpenAI-style APIs (Groq uses the same format) | Buying the phone |
| `userdata.get(...)` | Reads your key from Colab Secrets, so it never appears in the code | Taking the key out of a locker |
| `OpenAI(...)` | Creates a client object and stores the key and server address inside it. **No network call yet.** | Setting up the phone: SIM + number to dial |
| `.create(...)` | Sends **one** request: model + messages. Waits for the reply. | Making the call |
| `messages` | The conversation: `system` = your instructions, `user` = the question, `assistant` = earlier replies | A stage-play script |
| `response.choices[0].message.content` | Digs the reply text out of the response object | Parcel → packet → envelope → letter |

> **Design lens (for those who know OOP)**
>
> `openai` is the package, `OpenAI` the class (a blueprint), `client` the object. The client is a **Facade** over HTTP, JSON, authentication and retries; `chat` and `completions` are nested objects (**composition**); the key is passed in by **constructor injection**, read from configuration outside the code.

### Where does the constructor get the key and address?

First match wins, separately for the key and the address. The address has a default; a personal key cannot.

*[Interactive widget in the HTML version: Try it: what does the constructor end up with?]*

### What happens when you call `.create()`

The call is synchronous: your program pauses on this line until the reply arrives (`AsyncOpenAI` exists for non-blocking code).

Press **Send request** to watch one call travel to Groq and back.

### Opening the reply

The highlighted path is `response.choices[0].message.content`: dots for attributes, brackets for list positions.

response

| Common error | Meaning | Fix |
| --- | --- | --- |
| "api\_key client option must be set" | The key was never loaded | Check the secret's name and that Notebook access is on |
| `401` AuthenticationError | Wrong or expired key | Create a new key |
| `404` model not found | Old or misspelt model name | Check names with `client.models.list()` |
| `429` RateLimitError | Too many requests on one key | Wait and retry; one key per student |

*[Animated video in the HTML version: Watch: the journey of one API call]*

> **Remember**
>
> - Constructor = set up once, no network. `create()` = one request, one reply.
> - The text is in `response.choices[0].message.content`.

#### Check yourself

**1. In this program, which line actually sends a request over the internet?**

- A from openai import OpenAI
- B client = OpenAI(api\_key=..., base\_url=...)
- **C client.chat.completions.create(...) ✓**
- D print(...)

*Why:* The constructor only stores settings. create() is the call that travels to Groq and back.

**2. Why do we pass base\_url="https://api.groq.com/openai/v1" ?**

- **A Without it, the client sends requests to OpenAI's server by default ✓**
- B It makes the model faster
- C It stores the API key safely
- D It chooses the temperature

*Why:* The OpenAI class defaults to OpenAI's address. Groq speaks the same format, so changing the address (plus key and model) is all it takes.

## Today's build: Sweet Crumbs' first answer

Same five lines, now with the bakery's facts in the system message and a low temperature, using everything from today.

```python
SYSTEM = """ROLE:   You are the assistant for Sweet Crumbs Home Bakery.
FACTS:  We bake to order. Orders need 24 hours' notice. All cakes have eggless versions.
        Plum cake Rs 500. Chocolate cake Rs 650. Cupcake Rs 80.
RULES:  Never promise a delivery time. If the answer isn't in FACTS, say "I'll check with the owner."
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    temperature=0.2,                              # facts and prices: keep it focused
    messages=[{"role": "system", "content": SYSTEM},
              {"role": "user",   "content": "Can I get an eggless cake today evening?"}],
)
print(response.choices[0].message.content)
print(response.usage)                             # tokens used = what you pay for
```

> **Expected behaviour**
>
> The bot should say eggless is available but orders need 24 hours' notice, so today evening isn't possible. If it promises "yes, today", read the system message again: which fact did it ignore?

### Your 10%: try it different ways

1. **Temperature:** ask "Write a tagline for Sweet Crumbs" three times at 0.2, then three times at 1.2. Compare.
2. **Hallucination:** delete the FACTS line and ask "Do you deliver to Kakinada?" What does it invent?
3. **No memory:** make two separate calls: "My name is Ravi", then "What is my name?". Then put both in one messages list and try again.
4. **Tokens:** ask the same question in English and in Telugu and compare `response.usage.prompt_tokens`.
5. **Your business:** rewrite SYSTEM for the business you chose (5 facts, 3 rules) and ask 3 real customer questions.

> **Before Day 2**
>
> Write down the 10 questions customers ask your business most. On Day 2 we turn them into a system prompt, a chatbot that remembers, and your first test file.

## Summary: Day 1 in one table

| Idea | One line | Analogy |
| --- | --- | --- |
| Why now | Ready-made models through an API | Swiggy instead of a restaurant |
| LLM | Predicts the next token, in a loop | Super-autocomplete |
| Token | ≈ ¾ word; the unit of cost and limits | Lego bricks |
| Temperature | Low = focused; high = creative | Strict evaluator vs creative teacher |
| No memory | Your code resends the history | Doctor + receptionist |
| Context window | One token budget, answer included | 5-litre bottle |
| Hallucination | Plausible, not true; fix with facts | Bluffing in a viva → open-book exam |
| AI engineer | Builds products on existing models | Builds the car, not the engine |
| API call | Constructor once; `create()` per question | Set up the phone, then call |

Ai Agents Workshop · Level 1 · Day 1 tutorial, prepared 17 November 2026. Model names were checked in November 2026; check the provider's model list before teaching, as names change often. Token splits in the playground and videos are simplified to show the idea; real tokenizers differ.
