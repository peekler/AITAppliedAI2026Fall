---
name: study-guide
description: Turns a text, a note or a file into a one-page study guide with a short summary, key terms and quiz questions, always in the same format. Use when the user asks for a study guide, study sheet, revision notes, a summary to learn from, or quiz questions about a text or file.
---

# Study guide

Create a study guide from the material the user points to (an open file, a file path, or pasted text).

## Steps

1. Read the whole material first. If it is longer than about ten pages, tell the user and ask which part to cover.
2. Read `resources/template.md` in this skill folder. The output must follow that template exactly: same headings, same order, same number of items.
3. Fill in the template using only the material. Do not add facts that are not in it.
4. Save the result next to the source file as `<source name>_study_guide.md`. If the text was pasted, show the guide in the chat instead.
5. Tell the user in one sentence where the file is.

## Rules

- Plain language: explain every key term in one sentence a first-year student understands.
- Quiz questions must be answerable from the material, and each has a one-sentence answer.
- Mix the difficulty: two easy, two medium, one hard question.
- Write in the language of the material.

