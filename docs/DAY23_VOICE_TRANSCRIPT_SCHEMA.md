# Day 23 – Voice Transcript Schema

## Purpose

A transcript entry represents **one utterance** (one turn from one speaker), not an entire screening conversation. A screening session contains an ordered collection of transcript entries.

This keeps the transcript granular: an AI question and the candidate's answer are stored as separate entries and can be associated with the same Day 22 `question_id`.

## Schema

The canonical JSON Schema is `schemas/voice_transcript.schema.json` (JSON Schema Draft 2020-12). A two-entry example is in `data/examples/voice_transcript_example.json`.

## Field definitions

| Field | Required | Meaning |
|---|---:|---|
| `transcript_id` | Yes | Unique ID for one utterance. |
| `session_id` | Yes | Screening session that contains the utterance. |
| `candidate_id` | Yes | Candidate associated with the session. |
| `job_id` | Yes | Job associated with the session. |
| `question_id` | Yes, nullable | Day 22 question ID; null for session-level speech not tied to a question. |
| `speaker` | Yes | `ai_interviewer` or `candidate`. |
| `message_type` | Yes | `question`, `answer`, `follow_up`, `clarification`, `greeting`, `closing`, or `system_notice`. |
| `transcript.raw_text` | Yes | Original transcription output; preserve it unchanged. |
| `transcript.normalized_text` | Yes, nullable | Cleaned text for downstream processing; null until normalized. |
| `transcript.language` | Yes | BCP 47 language tag, e.g. `en`, `en-IN`, `ml-IN`. |
| `timestamp.recorded_at` | Yes | UTC persistence time. |
| `timestamp.started_at` | Yes | UTC utterance start time. |
| `timestamp.ended_at` | Yes | UTC utterance end time. |
| `confidence.score` | Yes, nullable | ASR confidence in the inclusive range 0–1; null if unavailable. |
| `confidence.source` | Yes | `speech_recognition`, `manual_transcription`, or `unknown`. |
| `confidence.model` | Yes, nullable | ASR model identifier, if supplied. |
| `sequence_number` | Yes | One-based order within the session. |
| `audio_reference` | No | Optional secure reference to stored audio; never embed audio bytes in this JSON record. |

## Design rules

1. Store timestamps in ISO 8601 UTC format, ending in `Z`.
2. Keep `raw_text` immutable. Normalization writes to `normalized_text` rather than overwriting the original.
3. Store confidence as a number from 0 to 1, not a percentage. Do not invent a score when the speech recognition provider does not return one; use `null`.
4. Use the existing Day 22 `question_id` as the link to the screening question bank. Do not copy the entire question object into every transcript entry.
5. `question_id` may be null for greetings, closings, and other session-level utterances.
6. Use `sequence_number` to preserve conversation order; timestamps alone may not reliably order simultaneous or delayed events.
7. Candidate and job identifiers are repeated on each entry to make transcript records independently traceable. The session remains the authoritative grouping boundary; later persistence design should enforce consistency between the session and its entries.
8. Audio should be stored separately in controlled storage. `audio_reference` is a private storage key/reference, not a publicly accessible URL.

## Scope note

This is the **transcript-entry schema only**. The complete screening-session structure, database relationships, and transcript normalization pipeline are separate Day 23 design tasks and will be defined in subsequent steps.
