---
name: skill-finder
description: 當使用者說「幫我找…的 skill」「有沒有可以…的技能」時，到 ClawHub 搜尋、比較，使用者同意後才安裝。
---

# Skill Finder

1. 把使用者的需求換成 2–3 個英文關鍵字，再準備一組簡體中文關鍵字（ClawHub 用繁體中文搜不到東西）。
2. 先用英文執行 `openclaw skills search "<關鍵字>" --limit 8`，再用簡體中文搜一次；結果太少或不相關，就換一組關鍵字再搜。
3. 挑最相關的 3 個，用繁體中文列出：名稱（@作者/名稱）、一句話說明它能做什麼。標示「Not scanned by ClawHub」或名稱以 skills-sh: 開頭的，不要推薦。
4. 問使用者要裝哪一個。使用者明確說要裝之前，不要安裝。
5. 使用者選好後，先執行 `openclaw skills verify <名稱>`，只看 `security.status`、`security.verdict`、`security.summary` 三項，用一句話告訴使用者掃描結果；status 是 clean 才執行 `openclaw skills install <名稱>`。
6. 裝好後，給使用者一句可以直接拿來試用的話。如果新 skill 還沒生效，請使用者傳 /new 開新對話再試。

## 安全規則

- 掃描有警告，或要求密碼、API 金鑰、連工作帳號的 skill：先說明風險，建議換一個。
- 不安裝要求付款或來源不明的 skill。
- 找不到就直說，並建議使用者換個說法或換關鍵字。
