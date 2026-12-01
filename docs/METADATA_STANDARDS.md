
# Zecpath AI – Metadata Standards

**Document:** Day 23 – Transcript Data Architecture  
**Version:** 1.0.0  
**Status:** Initial specification

## 1. Purpose

This document defines the metadata standards used by Zecpath AI to store, identify, organize and process voice-based candidate screening interactions.

The standards ensure consistency across transcript entries, screening sessions and AI processing components.

## 2. Identifier Standards

All identifiers must be unique within their respective entity types.

| Field | Format | Example | Description |
|---|---|---|---|
| session_id | SES_ followed by unique ID | SES_000001 | Screening session identifier |
| transcript_id | TRN_ followed by unique ID | TRN_000001 | Transcript entry identifier |
| candidate_id | CAN_ followed by unique ID | CAN_000001 | Candidate identifier |
| job_id | JOB_ followed by unique ID | JOB_000001 | Job identifier |
| question_id | Existing Day 22 question ID | PY_INT_001 | Screening question reference |
| interaction_id | INT_ followed by unique ID | INT_000001 | Question interaction identifier |

Identifiers must:
- Be non-empty strings.
- Remain stable after creation.
- Never be reused for another record.
- Preserve references between related records.

Production identifiers should use collision-resistant generation rather than relying on sequential IDs alone.

## 3. Timestamp Standards

All timestamps must follow ISO 8601 format and use UTC.

Example:

`2026-11-24T09:30:15.000Z`

| Field | Description |
|---|---|
| created_at | Time the record was created |
| started_at | Time the screening session started |
| ended_at | Time the screening session ended |
| updated_at | Time the session was last updated |
| asked_at | Time the AI asked a question |
| answered_at | Time the candidate answered |
| transcript started_at | Start time of the utterance |
| transcript ended_at | End time of the utterance |

Rules:
- Use UTC for storage.
- Include the timezone indicator (`Z`).
- Use millisecond precision where available.
- Do not replace missing timestamps with invented values.
- Ensure end timestamps do not precede start timestamps.

## 4. Confidence Level Standards

Confidence values must be numeric values between 0.0 and 1.0.

### 4.1 Speech Recognition Confidence

Represents how confident the speech recognition system is about the accuracy of the transcribed words.

Example:

```json
{
  "score": 0.96,
  "source": "speech_recognition",
  "model": "example-asr-model"
}
```

### 4.2 AI Answer Extraction Confidence

Represents how confident the AI system is about the structured information extracted from the candidate's response.

Example:

```json
{
  "extraction_status": "completed",
  "value": "2 years",
  "confidence": 0.94,
  "model": "example-extraction-model"
}
```

Important:
- Speech recognition confidence and AI extraction confidence are separate metrics.
- A high transcription confidence does not guarantee a correct answer extraction.
- A confidence score must not be treated as a candidate suitability score.
- Store null when a confidence score is unavailable.
- Do not invent confidence values.

## 5. Speaker Standards

The speaker field identifies who produced an utterance.

Allowed values:

| Value | Description |
|---|---|
| ai | AI interviewer |
| candidate | Candidate responding to the AI |

Each transcript entry must identify its speaker.

## 6. Message Type Standards

The message_type field describes the purpose of an utterance.

Recommended values:

| Value | Description |
|---|---|
| question | Initial screening question |
| answer | Candidate response |
| follow_up | Additional question or clarification |
| clarification | Clarification requested during conversation |
| system_message | Non-conversational system-generated message |

The message type must accurately represent the utterance.

## 7. Transcript Normalization Rules

Transcript processing must preserve the original speech-to-text output.

### 7.1 Raw Text

- Store the original speech recognition output.
- Do not silently rewrite or correct the candidate's words.
- Preserve the original meaning and wording.

### 7.2 Normalized Text

The normalized version may:
- Remove unnecessary leading and trailing whitespace.
- Normalize repeated spaces.
- Correct obvious punctuation and formatting issues.
- Standardize text encoding to UTF-8.

It must not:
- Change the candidate's intended meaning.
- Remove important technical terms.
- Convert uncertain speech into confirmed facts.
- Add information that the candidate did not provide.

### 7.3 Language

- Use BCP 47 language tags where possible.
- Examples: `en`, `en-IN`, `ml-IN`.
- Preserve the original language of the response.
- Do not translate automatically unless a translation process is explicitly performed.

## 8. Question and Session Relationships

A screening session may contain multiple question interactions.

Each question interaction:
- References an existing Day 22 question using question_id.
- Preserves the exact question wording used through question_text_snapshot.
- Contains its own interaction_id.
- Maintains its conversation sequence number.
- References associated transcript entries.

A transcript entry may reference a question_id when associated with a specific question.

Session-level transcript_entry_ids must preserve the conversation order.

## 9. Data Integrity Rules

1. Every transcript entry must belong to an existing screening session.
2. Candidate and job identifiers must match the associated session.
3. Question IDs must exist in the Day 22 question bank when provided.
4. Transcript IDs must be unique.
5. Sequence numbers must preserve conversation order.
6. Every interaction must reference valid transcript entries.
7. Completed sessions must have an ended_at timestamp.
8. Incomplete or failed interactions must not be represented as successfully completed answers.
9. Missing or uncertain values must remain explicitly unavailable rather than being fabricated.

## 10. Privacy and Security Considerations

- Candidate transcripts may contain personal information.
- Access must be restricted to authorized users and services.
- Sensitive information should not be unnecessarily duplicated.
- Transcript retention and deletion must follow the organization's data retention policy.
- Logs must not expose complete candidate transcripts or unnecessary personal information.

## 11. Related Schemas

The metadata standards are used by:

- `schemas/voice_transcript.schema.json`
- `schemas/ai_screening_data.schema.json`

Example data:

- `data/examples/voice_transcript_example.json`
- `data/examples/ai_screening_session_example.json`

## 12. Future Extensions

The architecture may later support:

- Multilingual transcription.
- Audio file references.
- Speaker diarization.
- Speech-to-text model version tracking.
- Transcript revision history.
- Translation metadata.
- Human-reviewed transcription corrections.

These extensions must preserve the existing metadata standards and backward compatibility wherever possible.
