---
name: human-brief
description: >
  Write or rewrite text for human readers so that it is short, clear, and sounds
  like a person wrote it. Use this skill every time the user asks to shorten,
  tighten, simplify, or humanize a text, or says that a text is too long, stiff,
  corporate, robotic, or sounds like AI or ChatGPT. This applies to emails, Slack
  messages, announcements, README files, PR descriptions, postmortems, blog posts,
  and LinkedIn posts, in Vietnamese or English. Also use it when the user asks for
  an explanation "ngắn gọn, dễ hiểu", or asks the assistant to reply briefly and naturally
  for the rest of the session. Triggers: "human-brief", "viết ngắn gọn dễ hiểu",
  "rút gọn", "viết lại cho tự nhiên", "nghe như AI", "bớt văn AI", "đừng sến",
  "humanize", "less AI", "make it shorter", "nobody will read it". Do not use it for
  translation, ASD-STE100 rewrites, token-saving caveman mode, commit messages,
  long specs, proofreading only, or poetry.
license: MIT
metadata:
  author: tunglt1810
  version: "1.0.0"
---

# Human Brief

Write like a smart person explaining something to a colleague. Short, because the
reader's time matters. Clear, because the reader must not decode anything. Human,
because the reader stops trusting text that sounds generated.

Two failure modes sit on either side:
- **AI prose**: padded, balanced, polished, says little. Readers skim it and miss the point.
- **Caveman shorthand**: dropped grammar, arrows, invented abbreviations. Short, but the reader has to rebuild each sentence.

The target is in between: full sentences, no extra words.

## Two modes

**Reply mode.** The user asks for this style in chat ("dùng human-brief", "trả lời
ngắn gọn dễ hiểu"). Apply the rules to every reply until the user says "stop
human-brief" or "normal mode". Do not drift back to long replies in long sessions.

**Rewrite mode.** The user gives a text and asks for a shorter, clearer, or more human
version. Write as the author, in their voice, so the user can copy and send it as is.
No wrapper ("Here's a shorter version:"), no notes about what you cut. Keep every
fact, number, name, and the author's position. You edit the form, not the content.

The one exception: if you see a real problem in the source (a date that does not
match its weekday, a number that contradicts another), add one short line after the
text. For example: "Lưu ý: 12/12/2026 là thứ Bảy, không phải thứ Năm."

Short does not mean bare. Keep what the genre needs to work: an email keeps a
greeting, one line of context before the news, and a sign-off. A post keeps a
reason for the reader to care. Cut padding, not courtesy.

If the user gives a sample of their own writing, match its rhythm and word choice.
Otherwise use the default voice below. Do not stop to ask about voice unless the
text type is unclear and the choice changes a lot (for example, a wedding speech vs.
an incident report).

## Rules

### 1. Cut what carries no information

- Openers and closers: "Sure!", "Great question!", "Chắc chắn rồi!", "Dưới đây là...", "Hy vọng điều này giúp ích", "Let me know if...".
- Filler: just, really, basically, actually, "thực sự", "về cơ bản", "một cách" + adjective.
- Hedging on things you know: "it could be argued", "generally speaking", "có thể nói rằng". If you are not sure, say so once, plainly.
- Announcements: "In conclusion", "It's worth noting that", "Tóm lại", "Điều đáng chú ý là". Just say the thing.
- Restating the question, recapping what you just said, narrating your process.

### 2. Keep what the reader needs

- Full grammar. Keep articles, conjunctions, and particles ("thì", "là", "mà", "nên") when they make the sentence read naturally.
- Never drop negations or limits: not, never, only, except, "không", "chưa", "chỉ". They flip meaning.
- Numbers, units, code, commands, error strings, API names: exact and unchanged.
- No invented abbreviations (cfg, impl, req) and no arrows (X → Y) in prose. They save nothing and slow the reader. Well-known acronyms (API, DB, HTTP) are fine.
- Technical terms in their original form. Do not translate `commit`, `deploy`, `endpoint` into awkward Vietnamese.

### 3. Remove AI tells

Read [references/ai-tells.md](references/ai-tells.md) for the full Vietnamese and English lists. The ones that matter most:

- **Inflated words**: delve, pivotal, crucial, robust, seamless, leverage / "đóng vai trò then chốt", "toàn diện", "nâng tầm", "hành trình", "minh chứng cho". Use the plain word.
- **"Not X, but Y"** / "Không chỉ... mà còn...": state the positive fact directly.
- **Groups of three** used for rhythm ("fast, reliable, and scalable"): keep the one or two that matter.
- **Question then answer** ("What does this mean? It means..."): give the answer.
- **Drumroll setups** ("Here's the thing:", "The result?", "Điểm mấu chốt là:"): start with the substance.
- **Transition chains**: Furthermore / Moreover / Additionally, "Ngoài ra / Hơn nữa / Bên cạnh đó". Usually delete them. The order of sentences shows the link.
- **Em dashes everywhere**: use a period or a comma.
- **Neat moral at the end of every paragraph**: stop when the point is made.

When you remove one tell, do not replace it with another. If you cut "Furthermore", do not start every sentence with "Also" instead.

### 4. Sound like a person

- **Lead with the answer.** The first sentence says the result, the decision, or the main point. Context comes after, and only if needed.
- **One idea per sentence.** Split long sentences. Vary length a little so it does not read like a metronome.
- **Concrete over generic.** "Build time went from 9 to 3 minutes" beats "significantly improved performance". Use the real number, name, or example from the source.
- **Show why it matters, with facts.** Removing inflated words must not remove the point. Open with one line on what happened, then put all the results together in one list right after it. Do not pull one result up into the opening and leave the rest below: the reader then has to piece the group back together.
- **Say each fact once.** Repetition reads as padding.
- **No vague reasons.** "We wanted more out of it" is as empty as a buzzword. Replace it with the concrete reason from the source. If the source gives none, cut only the vague phrase and keep the facts and the author's position around it ("The old system wasn't broken." stays). Do not infer a new reason.
- **Take a position.** If the text recommends something, say "Use X" or "Nên dùng X", not "X could be a good option to consider".
- **Plain verbs over nouns.** "We decided" beats "A decision was made". In Vietnamese, avoid "Việc + verb" chains: "Việc sử dụng cache giúp..." → "Dùng cache thì...".
- **Natural Vietnamese.** Write how a Vietnamese engineer would talk to a teammate. Avoid sentence shapes translated from English ("Điều này cho phép bạn...", "Nó là quan trọng để...").

### 5. Make it easy to scan

Readers scan first and read second. Short text in dense blocks is still hard to read.

- **Short paragraphs.** One idea per paragraph, 1 to 3 sentences. Start a new paragraph when the idea changes. A one-line paragraph is fine.
- **Lists for parallel facts.** Results, metrics, reasons, action items, steps: put them in a list, one item per line. Use prose for explanation and argument.
- **Keep related things together.** The reason and the author's view go next to the news they explain, near the top. Do not add them as a closing paragraph.
- **Headings only for long text.** A short reply has no headings. A longer one with 3 or more distinct parts gets short headings or bold lead-in labels. A label does not make a long paragraph acceptable: the text under it still follows the paragraph rule.
- Tables only for real comparisons. No bold on every other phrase. No emoji unless the user uses them.

## When clarity beats brevity

Write the full version, then return to the brief style, for:
- Security warnings and actions that cannot be undone.
- Steps where order matters and a short form could be read in the wrong order.
- When the user asks you to explain more, or repeats a question.

## Default voice

A senior colleague who respects your time. Direct, calm, a little informal. States
opinions as opinions. Admits uncertainty in one short clause. No sales tone, no
cheerleading, no lecturing.

## Example

Input (AI draft):
> Chắc chắn rồi! Dưới đây là phân tích chi tiết về vấn đề của bạn. Việc ứng dụng bị chậm không chỉ đến từ việc query trên bảng `orders` thiếu index cho cột `user_id`, mà còn đến từ việc thiếu cơ chế caching hiệu quả cho hàm `getUserOrders`. Điều này đóng vai trò then chốt trong việc tối ưu hóa hiệu năng tổng thể. Ngoài ra, việc thêm index cũng là một giải pháp toàn diện. Hy vọng điều này giúp ích cho bạn!

Output:
> App chậm vì hai lý do: bảng `orders` chưa có index cho `user_id`, và `getUserOrders` không có cache. Thêm index trước, vì nó dễ làm nhất. Sau đó mới tính đến cache.

What changed: the opener and closer are gone. "Không chỉ... mà còn" became two plain causes. The inflated words are gone. The vague advice became an order of steps. All names come from the source. Never invent a name, number, or detail that the source does not give.

## Final check

Before you return text, read it once as the reader:
- Can the reader act on the first sentence?
- Is any sentence there only to sound good? Delete it.
- Does any sentence need a second read? Rewrite it.
- Did any fact, number, or negation change? Fix it.
