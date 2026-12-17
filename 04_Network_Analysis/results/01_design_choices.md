| Choice | Decision |
|---|---|
| **Nodes** | Users (`author_id` codes) who sent or received at least one reply: 24,856. Channels are not nodes (the 3 channel-addressed replies are dropped). |
| **Edges** | One link per ordered user pair that has ≥1 reply (`parent_id` not empty, `reply_to_id` = a user), self-replies removed: 37,764 links from 44,218 replies. |
| **Direction** | Directed: replier → person replied to (`author_id → reply_to_id`). In-degree = how many different people answer you. |
| **Weight** | Number of replies from A to B (max 32, mean 1.17). |
| **Time window** | All comments, 02 Apr 2024 – 21 Nov 2026 (phases P0–P4 pooled; per-phase networks in step 6). Spam and duplicate rows are kept so replies stay attached to their parents. |
