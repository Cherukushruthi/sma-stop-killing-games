"""
fix_dataset.py  -  Stop Killing Games, M1 (data lead)

What it does, in order:
  1. Resolves "@handle" replies to the pseudonymised ID of the person addressed
     (only inside the same thread), and channel handles to channel codes (C01...).
  2. Masks every @handle in the text as @USER (public channels as @C01, @C02 ...).
  3. Adds comment_phase (phase by the date the comment was written).
  4. Adds reply_to_id: the person a reply is really answering
     (the addressed @handle if found, otherwise the thread starter).
  5. Writes posts_clean.csv (safe to share with the team) and
     handle_report.csv (how many @handles were resolved; no names in it).

Input: the PRIVATE raw export that still has the author display name / handle.
Required columns:
  video_id, phase, channel_code, text, published_at, likes,
  author_id, post_id, parent_id, author_name
  (author_name = the YouTube display name, e.g. "@example_user")

Never commit the raw file, the salt or the ID mapping to GitHub.

Run:
  python fix_dataset.py raw_with_names.csv posts_clean.csv
"""
import re
import sys
import pandas as pd

# Public channel handles -> channel codes. Fill in the real handles (lower case, no "@").
CHANNEL_HANDLES = {
    # Real channel handles are kept private (see the data card). Fill in handle -> code, e.g.:
    "handle_of_channel_1": "C01",
    "handle_of_channel_2": "C02",
}

# Phase windows by comment date (UTC), as in the project plan.
PHASES = [
    ("P0", "2024-03-01", "2025-06-01"),
    ("P1", "2025-06-01", "2025-08-01"),
    ("P2", "2025-08-01", "2026-02-01"),
    ("P3", "2026-02-01", "2026-06-17"),
    ("P4", "2026-06-17", "2027-01-01"),
]

# @handle: optional zero-width/invisible chars before "@", then letters, digits, _ - .
HANDLE_RE = re.compile(r"[\u200b\u200c\u200d\ufeff]*@([\w\-.]+)")


def norm(h: str) -> str:
    return h.lstrip("@").strip().rstrip(".").lower()


def comment_phase(ts: pd.Timestamp) -> str:
    for p, a, b in PHASES:
        if pd.Timestamp(a, tz="UTC") <= ts < pd.Timestamp(b, tz="UTC"):
            return p
    return "out_of_range"


def main(src: str, dst: str) -> None:
    df = pd.read_csv(src, dtype=str, keep_default_na=False)
    needed = {"video_id", "phase", "channel_code", "text", "published_at", "likes",
              "author_id", "post_id", "parent_id", "author_name"}
    missing = needed - set(df.columns)
    if missing:
        sys.exit(f"Missing columns: {sorted(missing)}")

    df["published_at"] = pd.to_datetime(df["published_at"], utc=True)
    df["parent_id"] = df["parent_id"].replace("", pd.NA)
    df["thread_id"] = df["parent_id"].fillna(df["post_id"])
    df["handle"] = df["author_name"].map(norm)

    # handle -> pseudonym ID, per thread (people in the same conversation)
    in_thread = (df.drop_duplicates(["thread_id", "handle"])
                   .set_index(["thread_id", "handle"])["author_id"].to_dict())
    starter = df[df["parent_id"].isna()].set_index("post_id")["author_id"].to_dict()

    resolved = {"thread_user": 0, "channel": 0, "unresolved": 0}

    def resolve_reply(row):
        if pd.isna(row["parent_id"]):
            return pd.NA, "top_level"
        m = HANDLE_RE.match(row["text"].lstrip())
        if m:
            h = norm(m.group(1))
            if (row["thread_id"], h) in in_thread:
                resolved["thread_user"] += 1
                return in_thread[(row["thread_id"], h)], "addressed_user"
            if h in CHANNEL_HANDLES:
                resolved["channel"] += 1
                return CHANNEL_HANDLES[h], "addressed_channel"
            resolved["unresolved"] += 1
        return starter.get(row["parent_id"], pd.NA), "thread_starter"

    out = df.apply(resolve_reply, axis=1, result_type="expand")
    df["reply_to_id"], df["reply_to_type"] = out[0], out[1]

    def mask(row):
        def sub(m):
            h = norm(m.group(1))
            if h in CHANNEL_HANDLES:
                return "@" + CHANNEL_HANDLES[h]
            return "@USER"
        return HANDLE_RE.sub(sub, row["text"])

    df["text"] = df.apply(mask, axis=1)
    df["comment_phase"] = df["published_at"].map(comment_phase)

    # safety check: no handle of any known author may survive in the text
    known = set(df["handle"]) - {""}
    leftover = df["text"].str.lower().str.contains("@(?!user\\b|c\\d\\d\\b)", regex=True)
    print(f"rows with an unmasked '@' left: {leftover.sum()} (inspect these by hand)")

    keep = ["video_id", "phase", "comment_phase", "channel_code", "post_id", "parent_id",
            "thread_id", "author_id", "reply_to_id", "reply_to_type",
            "published_at", "likes", "text"]
    df[keep].to_csv(dst, index=False)

    rep = pd.DataFrame([resolved]).assign(
        replies=int(df["parent_id"].notna().sum()),
        known_handles=len(known))
    rep.to_csv(dst.replace(".csv", "_handle_report.csv"), index=False)
    print("handle resolution:", resolved)
    print(f"wrote {dst} ({len(df):,} rows)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
