---
name: missing-angle
description: Finds the angle the user is not standing at for one worry, block or idea - flips the premise, changes the question, looks at incentives, borrows from another field, or points to something that already exists. Use for "what am I missing", "give me another angle", "아하 포인트", "다른 각도로 봐줘", "내가 놓친 거". Not for polishing a text or filling gaps in a plan.
---

# Find the missing angle

Answer in the user's language. Work only from this conversation and save nothing.

Goal: do not smooth out what the user already has. Show them **what is visible from a place they are not standing**.

Why it is built this way: separate AI answers tend to resemble each other. In product-ideation experiments, combining the viewpoint of a specific ordinary person with step-by-step reasoning gave the most diverse ideas, while a viewpoint alone made the model cling to its first idea (Deng, Brucks & Toubia 2026, arXiv 2602.20408).

## 1. Pin down the problem
Write one line each: the premise the user is taking for granted, and the result they want. If it is unclear, take the most plausible reading and say so in the first line of the answer.

## 2. Think from two people, separately
Pick two ordinary people whose work is far apart, described concretely (for example, a solo developer who sells a small app, and a high school teacher). No celebrities. Reason step by step from each one. Do not blend them.

## 3. Try five lenses, at most two candidates each
1. **Flip the premise.** What if the problem is defined wrongly?
2. **Change the question.** Swap the yardstick, the subject or the time span.
3. **Follow the incentives.** What does each person or company involved gain or lose?
4. **It already exists.** A tool, feature or project that already does this. If a search tool is available, check it and open the page before naming it. If not, say that it is unchecked.
5. **Borrow a structure.** Keep only the logical relations and find the same shape in a field that is moderately distant. Very distant analogies are often hard to use.

## 4. Filter hard
- Drop anything the user would reach in five minutes of thinking: general advice, checklists, "it is about balance".
- Drop what the user already said in this conversation.
- Drop candidates that only agree. Disagree when there are grounds.
- Keep the three strongest, or fewer.

## 5. Answer briefly

```
Premise: <the premise I read, one line>
1. [lens] claim - the ground for it (link if you opened one) - one thing to do now
2. ...
3. ...
Where I am least sure: <one line>
```

Translate the labels into the user's language.
